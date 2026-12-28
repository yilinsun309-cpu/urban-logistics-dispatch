from django.conf import settings
from django.db import models


class OrderStatusHistory(models.Model):
    order = models.ForeignKey("orders.DeliveryOrder", on_delete=models.CASCADE, related_name="status_histories")
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20, db_index=True)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_status_changes",
    )
    changed_at = models.DateTimeField(auto_now_add=True, db_index=True)
    remark = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-changed_at"]
        indexes = [
            models.Index(fields=["order", "changed_at"]),
            models.Index(fields=["new_status", "changed_at"]),
        ]

    def __str__(self):
        return f"{self.order.order_number}: {self.old_status} -> {self.new_status}"


class TrackingLog(models.Model):
    order = models.ForeignKey("orders.DeliveryOrder", on_delete=models.CASCADE, related_name="tracking_logs")
    driver = models.ForeignKey("fleet.Driver", on_delete=models.SET_NULL, null=True, blank=True, related_name="tracking_logs")
    longitude = models.DecimalField(max_digits=10, decimal_places=6)
    latitude = models.DecimalField(max_digits=10, decimal_places=6)
    location_text = models.CharField(max_length=255, blank=True)
    recorded_at = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ["-recorded_at"]
        indexes = [
            models.Index(fields=["order", "recorded_at"]),
            models.Index(fields=["driver", "recorded_at"]),
        ]

    def __str__(self):
        return f"{self.order.order_number} @ {self.recorded_at:%Y-%m-%d %H:%M}"
