from django.conf import settings
from django.db import models
from django.urls import reverse

from apps.common_validators import validate_china_phone


class Customer(models.Model):
    LEVEL_NORMAL = "normal"
    LEVEL_SILVER = "silver"
    LEVEL_GOLD = "gold"
    LEVEL_CHOICES = [
        (LEVEL_NORMAL, "普通"),
        (LEVEL_SILVER, "银卡"),
        (LEVEL_GOLD, "金卡"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="customer",
    )
    name = models.CharField(max_length=80, db_index=True)
    phone = models.CharField(max_length=20, db_index=True, validators=[validate_china_phone])
    email = models.EmailField(blank=True)
    city = models.CharField(max_length=60, db_index=True)
    district = models.CharField(max_length=60, db_index=True)
    default_address = models.CharField(max_length=255)
    membership_level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default=LEVEL_NORMAL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["city", "district"])]

    def __str__(self):
        return f"{self.name} {self.phone}"

    def get_absolute_url(self):
        return reverse("customers:detail", args=[self.pk])
