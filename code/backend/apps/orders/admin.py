from django.contrib import admin

from .models import DeliveryOrder, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(DeliveryOrder)
class DeliveryOrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "customer", "status", "priority", "payment_status", "estimated_fee", "created_at")
    search_fields = ("order_number", "customer__name", "pickup_address", "delivery_address")
    list_filter = ("status", "priority", "payment_status", "service_area__city")
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "item_name", "category", "quantity", "weight_kg", "fragile")
    search_fields = ("item_name", "category", "order__order_number")
    list_filter = ("category", "fragile")
