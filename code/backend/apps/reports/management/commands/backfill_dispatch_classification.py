from django.core.management.base import BaseCommand
from django.db import transaction

from apps.orders.models import DeliveryOrder


class Command(BaseCommand):
    help = "Classify historical orders for the auto-dispatch / dispatcher-review workflow."

    def add_arguments(self, parser):
        parser.add_argument(
            "--manual-percent",
            type=int,
            default=15,
            help="Approximate percentage of historical dispatched orders classified as dispatcher-handled.",
        )
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        manual_percent = max(0, min(options["manual_percent"], 100))
        dry_run = options["dry_run"]

        dispatched_qs = DeliveryOrder.objects.filter(
            dispatch_task__isnull=False,
            payment_status=DeliveryOrder.PAYMENT_PAID,
        )
        manual_ids = [
            order_id
            for order_id in dispatched_qs.values_list("id", flat=True)
            if order_id % 100 < manual_percent
        ]
        auto_ids = [
            order_id
            for order_id in dispatched_qs.values_list("id", flat=True)
            if order_id % 100 >= manual_percent
        ]

        pending_paid_qs = DeliveryOrder.objects.filter(
            dispatch_task__isnull=True,
            status=DeliveryOrder.STATUS_PENDING,
            payment_status=DeliveryOrder.PAYMENT_PAID,
        )
        unpaid_qs = DeliveryOrder.objects.filter(payment_status=DeliveryOrder.PAYMENT_UNPAID)

        self.stdout.write(f"Historical dispatched orders -> auto-dispatch: {len(auto_ids)}")
        self.stdout.write(f"Historical dispatched orders -> manual handled: {len(manual_ids)}")
        self.stdout.write(f"Paid pending orders -> needs review: {pending_paid_qs.count()}")
        self.stdout.write(f"Unpaid orders -> not attempted: {unpaid_qs.count()}")

        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run only; no data changed."))
            return

        with transaction.atomic():
            DeliveryOrder.objects.filter(id__in=auto_ids).update(
                dispatch_mode=DeliveryOrder.DISPATCH_MODE_AUTO,
                auto_dispatch_status=DeliveryOrder.AUTO_DISPATCH_ASSIGNED,
                dispatch_review_reason="",
            )
            DeliveryOrder.objects.filter(id__in=manual_ids).update(
                dispatch_mode=DeliveryOrder.DISPATCH_MODE_MANUAL,
                auto_dispatch_status=DeliveryOrder.AUTO_DISPATCH_MANUAL_HANDLED,
                dispatch_review_reason="历史异常订单由调度员人工处理。",
            )
            pending_paid_qs.update(
                dispatch_mode=DeliveryOrder.DISPATCH_MODE_AUTO,
                auto_dispatch_status=DeliveryOrder.AUTO_DISPATCH_NEEDS_REVIEW,
                dispatch_review_reason="暂无可自动分配的合适司机或车辆，需要调度员审核。",
            )
            unpaid_qs.update(
                dispatch_mode=DeliveryOrder.DISPATCH_MODE_AUTO,
                auto_dispatch_status=DeliveryOrder.AUTO_DISPATCH_NOT_ATTEMPTED,
                dispatch_review_reason="订单尚未支付，暂不进入自动派单。",
            )

        self.stdout.write(self.style.SUCCESS("Historical dispatch classification completed."))
