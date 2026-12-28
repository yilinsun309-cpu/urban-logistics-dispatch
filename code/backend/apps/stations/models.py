from django.db import models
from django.urls import reverse

from apps.common_validators import validate_china_phone


class ServiceArea(models.Model):
    STATUS_ACTIVE = "active"
    STATUS_INACTIVE = "inactive"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "启用"),
        (STATUS_INACTIVE, "停用"),
    ]

    name = models.CharField(max_length=120)
    city = models.CharField(max_length=60, db_index=True)
    district = models.CharField(max_length=60, db_index=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE, db_index=True)

    class Meta:
        ordering = ["city", "district", "name"]
        unique_together = [("city", "district", "name")]

    def __str__(self):
        return f"{self.city}{self.district}-{self.name}"

    def get_absolute_url(self):
        return reverse("stations:area_detail", args=[self.pk])


class Station(models.Model):
    service_area = models.ForeignKey(ServiceArea, on_delete=models.PROTECT, related_name="stations")
    name = models.CharField(max_length=120)
    address = models.CharField(max_length=255)
    manager_name = models.CharField(max_length=80)
    phone = models.CharField(max_length=20, validators=[validate_china_phone])
    status = models.CharField(max_length=20, choices=ServiceArea.STATUS_CHOICES, default=ServiceArea.STATUS_ACTIVE, db_index=True)

    class Meta:
        ordering = ["service_area__city", "name"]
        indexes = [models.Index(fields=["status", "service_area"])]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("stations:station_detail", args=[self.pk])
