from django.conf import settings
from django.db import models

from apps.common_validators import validate_china_phone


class UserProfile(models.Model):
    ROLE_ADMIN = "admin"
    ROLE_DISPATCHER = "dispatcher"
    ROLE_DRIVER = "driver"
    ROLE_CUSTOMER = "customer"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "管理员"),
        (ROLE_DISPATCHER, "调度员"),
        (ROLE_DRIVER, "司机"),
        (ROLE_CUSTOMER, "客户"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CUSTOMER, db_index=True)
    display_name = models.CharField(max_length=80)
    phone = models.CharField(max_length=20, blank=True, db_index=True, validators=[validate_china_phone])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["role", "created_at"])]

    def __str__(self):
        return f"{self.display_name}（{self.get_role_display()}）"
