from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("display_name", "user", "role", "phone", "created_at")
    search_fields = ("display_name", "phone", "user__username")
    list_filter = ("role", "created_at")
