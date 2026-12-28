from decimal import Decimal

from django.db import models
from django.urls import reverse
from django.utils import timezone

from apps.common_validators import validate_china_phone


class DeliveryOrder(models.Model):
    STATUS_PENDING = "pending"
    STATUS_DISPATCHED = "dispatched"
    STATUS_DELIVERING = "delivering"
    STATUS_DELIVERED = "delivered"
    STATUS_CHOICES = [
        (STATUS_PENDING, "待处理"),
        (STATUS_DISPATCHED, "已派单"),
        (STATUS_DELIVERING, "配送中"),
        (STATUS_DELIVERED, "已送达"),
    ]

    PRIORITY_NORMAL = "normal"
    PRIORITY_URGENT = "urgent"
    PRIORITY_EXPRESS = "express"
    PRIORITY_CHOICES = [
        (PRIORITY_NORMAL, "普通"),
        (PRIORITY_URGENT, "加急"),
        (PRIORITY_EXPRESS, "特急"),
    ]

    PAYMENT_UNPAID = "unpaid"
    PAYMENT_PAID = "paid"
    DISPATCH_MODE_MANUAL = "manual"
    DISPATCH_MODE_AUTO = "auto"
    AUTO_DISPATCH_NOT_ATTEMPTED = "not_attempted"
    AUTO_DISPATCH_ASSIGNED = "auto_assigned"
    AUTO_DISPATCH_NEEDS_REVIEW = "needs_review"
    AUTO_DISPATCH_FAILED = "failed"
    AUTO_DISPATCH_MANUAL_HANDLED = "manual_handled"
    PAYMENT_STATUS_CHOICES = [
        (PAYMENT_UNPAID, "未支付"),
        (PAYMENT_PAID, "已支付"),
    ]

    DISPATCH_MODE_CHOICES = [
        (DISPATCH_MODE_MANUAL, "人工处理"),
        (DISPATCH_MODE_AUTO, "系统自动派单"),
    ]
    AUTO_DISPATCH_STATUS_CHOICES = [
        (AUTO_DISPATCH_NOT_ATTEMPTED, "未尝试"),
        (AUTO_DISPATCH_ASSIGNED, "已自动派单"),
        (AUTO_DISPATCH_NEEDS_REVIEW, "需要调度员审核"),
        (AUTO_DISPATCH_FAILED, "自动派单失败"),
        (AUTO_DISPATCH_MANUAL_HANDLED, "已人工处理"),
    ]

    order_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey("customers.Customer", on_delete=models.PROTECT, related_name="orders")
    service_area = models.ForeignKey("stations.ServiceArea", on_delete=models.PROTECT, related_name="orders")
    pickup_station = models.ForeignKey("stations.Station", on_delete=models.SET_NULL, null=True, blank=True, related_name="pickup_orders")
    delivery_station = models.ForeignKey("stations.Station", on_delete=models.SET_NULL, null=True, blank=True, related_name="delivery_orders")
    pickup_address = models.CharField(max_length=255)
    delivery_address = models.CharField(max_length=255)
    pickup_contact_name = models.CharField(max_length=80)
    pickup_contact_phone = models.CharField(max_length=20, db_index=True, validators=[validate_china_phone])
    delivery_contact_name = models.CharField(max_length=80)
    delivery_contact_phone = models.CharField(max_length=20, db_index=True, validators=[validate_china_phone])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default=PRIORITY_NORMAL, db_index=True)
    weight_kg = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    distance_km = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    estimated_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default=PAYMENT_UNPAID, db_index=True)
    dispatch_mode = models.CharField(max_length=20, choices=DISPATCH_MODE_CHOICES, default=DISPATCH_MODE_MANUAL, db_index=True)
    auto_dispatch_status = models.CharField(max_length=30, choices=AUTO_DISPATCH_STATUS_CHOICES, default=AUTO_DISPATCH_NOT_ATTEMPTED, db_index=True)
    dispatch_review_reason = models.TextField(blank=True)
    auto_dispatch_attempted_at = models.DateTimeField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["customer", "created_at"]),
            models.Index(fields=["service_area", "status"]),
            models.Index(fields=["payment_status", "created_at"]),
            models.Index(fields=["auto_dispatch_status", "created_at"]),
            models.Index(fields=["dispatch_mode", "status"]),
            models.Index(fields=["service_area", "auto_dispatch_status"]),
        ]

    def __str__(self):
        return f"{self.order_number}（{self.get_status_display()}）"

    def get_absolute_url(self):
        return reverse("orders:detail", args=[self.pk])

    @classmethod
    def calculate_fee(cls, distance_km, weight_kg, priority):
        distance = Decimal(str(distance_km or 0))
        weight = Decimal(str(weight_kg or 0))
        fee = Decimal("8.00") + distance * Decimal("2.20") + weight * Decimal("0.80")
        if priority == cls.PRIORITY_URGENT:
            fee += Decimal("15.00")
        elif priority == cls.PRIORITY_EXPRESS:
            fee += Decimal("30.00")
        return fee.quantize(Decimal("0.01"))

    @classmethod
    def estimate_distance(cls, pickup_station, delivery_station):
        if not pickup_station or not delivery_station:
            return Decimal("0.00")
        if pickup_station.service_area_id == delivery_station.service_area_id:
            base = Decimal("4.00")
        elif pickup_station.service_area.city == delivery_station.service_area.city:
            base = Decimal("12.00")
        else:
            base = Decimal("45.00")
        station_gap = abs((pickup_station.pk or 0) - (delivery_station.pk or 0))
        name_gap = abs(len(pickup_station.name or "") - len(delivery_station.name or ""))
        offset = Decimal((station_gap + name_gap) % 10) * Decimal("0.80")
        return (base + offset).quantize(Decimal("0.01"))

    @classmethod
    def next_order_number(cls):
        prefix = timezone.localtime().strftime("CN%Y%m%d")
        latest = cls.objects.filter(order_number__startswith=prefix).order_by("-order_number").first()
        if not latest:
            return f"{prefix}000001"
        sequence = int(latest.order_number[-6:]) + 1
        return f"{prefix}{sequence:06d}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.next_order_number()
        self.estimated_fee = self.calculate_fee(self.distance_km, self.weight_kg, self.priority)
        if not self.payment_status:
            self.payment_status = self.PAYMENT_UNPAID
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(DeliveryOrder, on_delete=models.CASCADE, related_name="items")
    item_name = models.CharField(max_length=120)
    category = models.CharField(max_length=80, blank=True, db_index=True)
    quantity = models.PositiveIntegerField(default=1)
    weight_kg = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fragile = models.BooleanField(default=False, db_index=True)
    remark = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["id"]
        indexes = [models.Index(fields=["order", "category"])]

    def __str__(self):
        return f"{self.item_name} x {self.quantity}"
