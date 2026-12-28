from django.conf import settings
from django.db import models
from django.urls import reverse

from apps.common_validators import validate_china_phone, validate_china_plate


class Driver(models.Model):
    STATUS_AVAILABLE = "available"
    STATUS_ASSIGNED = "assigned"
    STATUS_DELIVERING = "delivering"
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, "未接单"),
        (STATUS_ASSIGNED, "已派单"),
        (STATUS_DELIVERING, "派送中"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="driver",
    )
    name = models.CharField(max_length=80, db_index=True)
    phone = models.CharField(max_length=20, db_index=True, validators=[validate_china_phone])
    license_no = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE, db_index=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.00)
    current_station = models.ForeignKey("stations.Station", on_delete=models.PROTECT, related_name="drivers")
    assigned_vehicle = models.OneToOneField(
        "fleet.Vehicle",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_driver",
        verbose_name="绑定车辆",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["status", "current_station"]),
            models.Index(fields=["phone", "name"]),
        ]

    def __str__(self):
        plate = self.assigned_vehicle.plate_number if self.assigned_vehicle else "未绑定车辆"
        return f"{self.name}（{self.get_status_display()}，{plate}）"

    def get_absolute_url(self):
        return reverse("fleet:driver_detail", args=[self.pk])


class Vehicle(models.Model):
    TYPE_VAN = "van"
    TYPE_TRUCK = "truck"
    TYPE_ELECTRIC = "electric"
    TYPE_COLD_CHAIN = "cold_chain"
    TYPE_CHOICES = [
        (TYPE_VAN, "小型面包车"),
        (TYPE_TRUCK, "厢式货车"),
        (TYPE_ELECTRIC, "电动车"),
        (TYPE_COLD_CHAIN, "冷链车"),
    ]

    STATUS_AVAILABLE = "available"
    STATUS_IN_USE = "in_use"
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, "可用"),
        (STATUS_IN_USE, "使用中"),
    ]

    plate_number = models.CharField(max_length=20, unique=True, validators=[validate_china_plate])
    vehicle_type = models.CharField(max_length=20, choices=TYPE_CHOICES, db_index=True)
    capacity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE, db_index=True)
    station = models.ForeignKey("stations.Station", on_delete=models.PROTECT, related_name="vehicles")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["plate_number"]
        indexes = [
            models.Index(fields=["status", "station"]),
            models.Index(fields=["vehicle_type", "status"]),
        ]

    def __str__(self):
        return f"{self.plate_number}（{self.get_vehicle_type_display()}）"

    def get_absolute_url(self):
        return ""
