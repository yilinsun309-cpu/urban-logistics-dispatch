from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "amount", "method", "payment_status", "paid_at", "transaction_no")
    search_fields = ("order__order_number", "transaction_no")
    list_filter = ("method", "payment_status", "paid_at")
