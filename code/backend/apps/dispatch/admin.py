from django.contrib import admin

from .models import DispatchTask


@admin.register(DispatchTask)
class DispatchTaskAdmin(admin.ModelAdmin):
    list_display = ("order", "driver", "vehicle", "station", "task_status", "assigned_at", "completed_at")
    search_fields = ("order__order_number", "driver__name", "vehicle__plate_number", "station__name")
    list_filter = ("task_status", "station__service_area__city", "assigned_at")
