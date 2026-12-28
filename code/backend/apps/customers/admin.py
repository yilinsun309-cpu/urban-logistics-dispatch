from django.contrib import admin

from .forms import CustomerForm
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    form = CustomerForm
    list_display = ("name", "phone", "city", "district", "membership_level", "created_at")
    search_fields = ("name", "phone", "default_address")
    list_filter = ("city", "district", "membership_level")
