from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.dispatch.models import DispatchTask
from apps.fleet.models import Driver, Vehicle
from apps.orders.models import DeliveryOrder


class Command(BaseCommand):
    help = "Reset the demo driver account so the classroom workflow can start from a clean dispatchable state."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="driver")

    def handle(self, *args, **options):
        username = options["username"]
        user = User.objects.filter(username=username).first()
        if not user or not hasattr(user, "driver"):
            raise CommandError(f"User {username!r} does not have a driver profile.")

        driver = user.driver
        now = timezone.now()
        active_tasks = list(
            DispatchTask.objects.filter(
                driver=driver,
                task_status__in=[DispatchTask.STATUS_PENDING, DispatchTask.STATUS_DELIVERING],
            ).select_related("order", "vehicle")
        )

        with transaction.atomic():
            for task in active_tasks:
                task.task_status = DispatchTask.STATUS_COMPLETED
                task.completed_at = task.completed_at or now
                task.save(update_fields=["task_status", "completed_at"])

                task.order.status = DeliveryOrder.STATUS_DELIVERED
                task.order.payment_status = DeliveryOrder.PAYMENT_PAID
                task.order.save(update_fields=["status", "payment_status", "estimated_fee", "updated_at"])

                if task.vehicle_id:
                    task.vehicle.status = Vehicle.STATUS_AVAILABLE
                    task.vehicle.save(update_fields=["status"])

            driver.status = Driver.STATUS_AVAILABLE
            driver.save(update_fields=["status"])
            if driver.assigned_vehicle_id:
                driver.assigned_vehicle.status = Vehicle.STATUS_AVAILABLE
                driver.assigned_vehicle.save(update_fields=["status"])

        self.stdout.write(self.style.SUCCESS(f"Demo driver reset: {driver.name} ({username})"))
        self.stdout.write(f"Closed active tasks: {len(active_tasks)}")
        self.stdout.write(f"Driver status: {driver.status}")
        self.stdout.write(f"Vehicle status: {driver.assigned_vehicle.status if driver.assigned_vehicle else 'none'}")
        self.stdout.write(f"Demo area: {driver.current_station.service_area}")
        self.stdout.write(f"Pickup station first: {driver.current_station}")
