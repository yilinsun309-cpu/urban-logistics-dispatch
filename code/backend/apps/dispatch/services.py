from dataclasses import dataclass

from django.db import IntegrityError, transaction
from django.db.models import Case, IntegerField, Value, When
from django.utils import timezone

from apps.fleet.models import Driver, Vehicle
from apps.orders.models import DeliveryOrder
from apps.tracking.models import OrderStatusHistory

from .models import DispatchTask


DEMO_DRIVER_USERNAME = "driver"


@dataclass
class AutoDispatchResult:
    assigned: bool
    reason: str = ""
    task: DispatchTask | None = None


def _mark_review(order, reason, failed=False):
    order.dispatch_mode = DeliveryOrder.DISPATCH_MODE_AUTO
    order.auto_dispatch_status = (
        DeliveryOrder.AUTO_DISPATCH_FAILED if failed else DeliveryOrder.AUTO_DISPATCH_NEEDS_REVIEW
    )
    order.dispatch_review_reason = reason
    order.auto_dispatch_attempted_at = timezone.now()
    order.save(
        update_fields=[
            "dispatch_mode",
            "auto_dispatch_status",
            "dispatch_review_reason",
            "auto_dispatch_attempted_at",
            "estimated_fee",
            "updated_at",
        ]
    )
    return AutoDispatchResult(False, reason)


def find_auto_dispatch_driver(order):
    return (
        Driver.objects.filter(
            status=Driver.STATUS_AVAILABLE,
            current_station__service_area=order.service_area,
            assigned_vehicle__isnull=False,
            assigned_vehicle__status=Vehicle.STATUS_AVAILABLE,
            assigned_vehicle__capacity_kg__gte=order.weight_kg,
        )
        .exclude(dispatch_tasks__task_status=DispatchTask.STATUS_DELIVERING)
        .select_related("current_station", "assigned_vehicle")
        .annotate(
            demo_driver_rank=Case(
                When(user__username=DEMO_DRIVER_USERNAME, then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            )
        )
        .order_by("demo_driver_rank", "-rating", "id")
        .first()
    )


def try_auto_dispatch(order, assigned_by=None):
    order = DeliveryOrder.objects.select_related(
        "service_area",
        "pickup_station",
        "delivery_station",
    ).get(pk=order.pk)

    if hasattr(order, "dispatch_task"):
        return AutoDispatchResult(True, "订单已经有派单任务。", order.dispatch_task)

    if order.payment_status != DeliveryOrder.PAYMENT_PAID:
        return _mark_review(order, "订单尚未完成支付。", failed=True)

    if order.status != DeliveryOrder.STATUS_PENDING:
        return _mark_review(order, "订单当前不是待处理状态。", failed=True)

    if not order.pickup_station_id or not order.delivery_station_id:
        return _mark_review(order, "取货站点或收货站点缺失。")

    if not order.pickup_address or not order.delivery_address:
        return _mark_review(order, "取货地址或收货地址不完整。")

    if order.priority in [DeliveryOrder.PRIORITY_URGENT, DeliveryOrder.PRIORITY_EXPRESS]:
        return _mark_review(order, "高优先级订单需要调度员审核。")

    driver = find_auto_dispatch_driver(order)
    if not driver:
        return _mark_review(order, "没有符合服务区域和载重要求的可用司机车辆。")

    old_status = order.status
    try:
        with transaction.atomic():
            task = DispatchTask.objects.create(
                order=order,
                driver=driver,
                vehicle=driver.assigned_vehicle,
                station=driver.current_station,
                assigned_by=assigned_by,
                task_status=DispatchTask.STATUS_PENDING,
            )
            order.status = DeliveryOrder.STATUS_DISPATCHED
            order.dispatch_mode = DeliveryOrder.DISPATCH_MODE_AUTO
            order.auto_dispatch_status = DeliveryOrder.AUTO_DISPATCH_ASSIGNED
            order.dispatch_review_reason = ""
            order.auto_dispatch_attempted_at = timezone.now()
            order.save(
                update_fields=[
                    "status",
                    "dispatch_mode",
                    "auto_dispatch_status",
                    "dispatch_review_reason",
                    "auto_dispatch_attempted_at",
                    "estimated_fee",
                    "updated_at",
                ]
            )
            OrderStatusHistory.objects.create(
                order=order,
                old_status=old_status,
                new_status=order.status,
                changed_by=assigned_by,
                remark="系统自动派出已支付普通订单。",
            )
    except IntegrityError:
        return _mark_review(order, "自动派单发生冲突，需要调度员审核。", failed=True)

    return AutoDispatchResult(True, task=task)
