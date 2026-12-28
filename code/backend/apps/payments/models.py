from django.db import models
from django.urls import reverse


class Payment(models.Model):
    METHOD_WECHAT = "wechat"
    METHOD_ALIPAY = "alipay"
    METHOD_BANK_CARD = "bank_card"
    METHOD_CASH = "cash"
    METHOD_MONTHLY = "monthly"
    METHOD_CHOICES = [
        (METHOD_WECHAT, "微信支付"),
        (METHOD_ALIPAY, "支付宝"),
        (METHOD_BANK_CARD, "银行卡"),
        (METHOD_CASH, "现金"),
        (METHOD_MONTHLY, "月结"),
    ]

    STATUS_UNPAID = "unpaid"
    STATUS_PAID = "paid"
    STATUS_CHOICES = [
        (STATUS_UNPAID, "未支付"),
        (STATUS_PAID, "已支付"),
    ]

    order = models.OneToOneField("orders.DeliveryOrder", on_delete=models.CASCADE, related_name="payment")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, blank=True, db_index=True)
    payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_UNPAID, db_index=True)
    paid_at = models.DateTimeField(null=True, blank=True, db_index=True)
    transaction_no = models.CharField(max_length=100, unique=True, null=True, blank=True)

    class Meta:
        ordering = ["-paid_at", "-id"]
        indexes = [
            models.Index(fields=["payment_status", "paid_at"]),
            models.Index(fields=["method", "payment_status"]),
        ]

    def __str__(self):
        return f"{self.order.order_number} {self.amount}"

    def get_absolute_url(self):
        return reverse("payments:detail", args=[self.pk])
