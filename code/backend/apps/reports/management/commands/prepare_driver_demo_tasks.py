from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.customers.models import Customer
from apps.dispatch.models import DispatchTask
from apps.fleet.models import Driver, Vehicle
from apps.orders.models import DeliveryOrder, OrderItem
from apps.payments.models import Payment
from apps.tracking.models import OrderStatusHistory


class Command(BaseCommand):
    help = "Create several paid pending dispatch tasks for the demo driver account."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="driver")
        parser.add_argument("--count", type=int, default=5)

    def handle(self, *args, **options):
        username = options["username"]
        count = options["count"]
        user = User.objects.filter(username=username).first()
        if not user or not hasattr(user, "driver"):
            raise CommandError(f"User {username!r} does not have a driver profile.")

        driver = user.driver
        if not driver.assigned_vehicle:
            raise CommandError(f"Driver {driver.name} has no assigned vehicle.")

        vehicle = driver.assigned_vehicle
        station = driver.current_station
        service_area = station.service_area
        customer = Customer.objects.first()
        if not customer:
            raise CommandError("No customer exists.")

        other_station = (
            service_area.stations.exclude(pk=station.pk).filter(status="active").first()
            or service_area.stations.filter(status="active").first()
            or station
        )

        created = 0
        with transaction.atomic():
            vehicle.status = Vehicle.STATUS_AVAILABLE
            vehicle.station = station
            vehicle.save(update_fields=["status", "station"])

            for i in range(count):
                weight = Decimal("5.00") + Decimal(i)
                distance = DeliveryOrder.estimate_distance(station, other_station)
                order = DeliveryOrder.objects.create(
                    customer=customer,
                    service_area=service_area,
                    pickup_station=station,
                    delivery_station=other_station,
                    pickup_address=station.address,
                    delivery_address=other_station.address,
                    pickup_contact_name="演示取货人",
                    pickup_contact_phone="13800000010",
                    delivery_contact_name="演示收货人",
                    delivery_contact_phone="13800000011",
                    status=DeliveryOrder.STATUS_DISPATCHED,
                    priority=DeliveryOrder.PRIORITY_URGENT if i % 2 else DeliveryOrder.PRIORITY_NORMAL,
                    weight_kg=weight,
                    distance_km=distance,
                    payment_status=DeliveryOrder.PAYMENT_PAID,
                )
                OrderItem.objects.create(
                    order=order,
                    item_name=f"演示货物{i + 1}",
                    category="演示",
                    quantity=1,
                    weight_kg=weight,
                    fragile=False,
                )
                Payment.objects.create(
                    order=order,
                    amount=order.estimated_fee,
                    method=Payment.METHOD_WECHAT,
                    payment_status=Payment.STATUS_PAID,
                    transaction_no=f"PAY{order.order_number}",
                )
                DispatchTask.objects.create(
                    order=order,
                    driver=driver,
                    vehicle=vehicle,
                    station=station,
                    task_status=DispatchTask.STATUS_PENDING,
                )
                OrderStatusHistory.objects.create(
                    order=order,
                    old_status="",
                    new_status=DeliveryOrder.STATUS_PENDING,
                    remark="演示订单创建",
                )
                OrderStatusHistory.objects.create(
                    order=order,
                    old_status=DeliveryOrder.STATUS_PENDING,
                    new_status=DeliveryOrder.STATUS_DISPATCHED,
                    remark=f"演示任务分配给司机 {driver.name}",
                )
                created += 1

            driver.status = Driver.STATUS_ASSIGNED if created else Driver.STATUS_AVAILABLE
            driver.save(update_fields=["status"])

        self.stdout.write(self.style.SUCCESS(f"Created demo tasks for {driver.name}: {created}"))
