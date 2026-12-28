from django.contrib import admin

from .models import OrderStatusHistory, TrackingLog


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ("order", "old_status", "new_status", "changed_by", "changed_at")
    search_fields = ("order__order_number", "remark")
    list_filter = ("new_status", "changed_at")


@admin.register(TrackingLog)
class TrackingLogAdmin(admin.ModelAdmin):
    list_display = ("order", "driver", "location_text", "longitude", "latitude", "recorded_at")
    search_fields = ("order__order_number", "driver__name", "location_text")
    list_filter = ("recorded_at",)
