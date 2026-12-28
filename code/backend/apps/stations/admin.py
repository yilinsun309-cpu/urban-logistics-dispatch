from django.contrib import admin

from .models import ServiceArea, Station


@admin.register(ServiceArea)
class ServiceAreaAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "district", "status")
    search_fields = ("name", "city", "district")
    list_filter = ("city", "status")


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ("name", "service_area", "manager_name", "phone", "status")
    search_fields = ("name", "address", "manager_name", "phone")
    list_filter = ("status", "service_area__city")
