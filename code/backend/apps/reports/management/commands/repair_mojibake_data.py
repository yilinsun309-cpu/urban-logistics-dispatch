import random

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.fleet.models import Driver, Vehicle
from apps.reports.management.commands.seed_china_logistics import FAMILY_NAMES, GIVEN_NAMES, PROVINCE_CODES


def chinese_name():
    return random.choice(FAMILY_NAMES) + random.choice(GIVEN_NAMES)


def plate_number(existing):
    while True:
        plate = (
            random.choice(PROVINCE_CODES)
            + random.choice("ABCDEFGHJKLMNPQRSTUVWXYZ")
            + "".join(random.choice("0123456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(5))
        )
        if plate not in existing:
            existing.add(plate)
            return plate


class Command(BaseCommand):
    help = "Repair demo driver names and vehicle plates that were stored as question marks by a bad charset import."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Only show how many rows would be repaired.")

    def handle(self, *args, **options):
        driver_qs = Driver.objects.filter(name__contains="?")
        vehicle_qs = Vehicle.objects.filter(plate_number__contains="?")
        driver_count = driver_qs.count()
        vehicle_count = vehicle_qs.count()

        if options["dry_run"]:
            self.stdout.write(f"Drivers to repair: {driver_count}")
            self.stdout.write(f"Vehicles to repair: {vehicle_count}")
            return

        existing_plates = set(Vehicle.objects.exclude(plate_number__contains="?").values_list("plate_number", flat=True))
        with transaction.atomic():
            for driver in driver_qs:
                driver.name = chinese_name()
                driver.save(update_fields=["name"])
            for vehicle in vehicle_qs:
                vehicle.plate_number = plate_number(existing_plates)
                vehicle.save(update_fields=["plate_number"])

        self.stdout.write(self.style.SUCCESS(f"Repaired drivers: {driver_count}"))
        self.stdout.write(self.style.SUCCESS(f"Repaired vehicles: {vehicle_count}"))
