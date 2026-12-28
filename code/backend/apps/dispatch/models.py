from django.conf import settings
from django.db import models
from django.urls import reverse


class DispatchTask(models.Model):
    STATUS_PENDING = "pending"
    STATUS_DELIVERING = "delivering"
    STATUS_COMPLETED = "completed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "待接单"),
        (STATUS_DELIVERING, "配送中"),
        (STATUS_COMPLETED, "已完成"),
    ]

    order = models.OneToOneField("orders.DeliveryOrder", on_delete=models.CASCADE, related_name="dispatch_task")
    driver = models.ForeignKey("fleet.Driver", on_delete=models.PROTECT, related_name="dispatch_tasks")
    vehicle = models.ForeignKey("fleet.Vehicle", on_delete=models.PROTECT, related_name="dispatch_tasks")
    station = models.ForeignKey("stations.Station", on_delete=models.PROTECT, related_name="dispatch_tasks")
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_dispatch_tasks",
    )
    task_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    assigned_at = models.DateTimeField(auto_now_add=True, db_index=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["-assigned_at"]
        indexes = [
            models.Index(fields=["driver", "task_status"]),
            models.Index(fields=["vehicle", "task_status"]),
            models.Index(fields=["station", "task_status"]),
            models.Index(fields=["task_status", "assigned_at"]),
        ]

    def __str__(self):
        return f"{self.order.order_number} - {self.driver.name}"

    def get_absolute_url(self):
        return reverse("dispatch:detail", args=[self.pk])
