from django.contrib import admin

from .models import Driver, Vehicle


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "license_no", "status", "assigned_vehicle", "rating", "current_station")
    search_fields = ("name", "phone", "license_no", "assigned_vehicle__plate_number")
    list_filter = ("status", "current_station__service_area__city")


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("plate_number", "vehicle_type", "capacity_kg", "station")
    search_fields = ("plate_number",)
    list_filter = ("vehicle_type", "station__service_area__city")
