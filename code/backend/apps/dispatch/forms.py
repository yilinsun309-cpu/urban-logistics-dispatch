from django import forms
from django.db.models import Case, IntegerField, Value, When

from apps.fleet.models import Driver, Vehicle
from apps.orders.models import DeliveryOrder

from .models import DispatchTask


DEMO_DRIVER_USERNAME = "driver"


def order_demo_driver_first(queryset):
    return queryset.annotate(
        demo_driver_rank=Case(
            When(user__username=DEMO_DRIVER_USERNAME, then=Value(0)),
            default=Value(1),
            output_field=IntegerField(),
        )
    ).order_by("demo_driver_rank", "name")


class DispatchTaskForm(forms.ModelForm):
    class Meta:
        model = DispatchTask
        fields = ["order", "driver"]
        labels = {
            "order": "异常订单",
            "driver": "人工分配司机",
        }

    def __init__(self, *args, order_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fixed_order = None

        locked_order_id = order_id or (self.instance.order_id if self.instance and self.instance.pk else None)
        if locked_order_id:
            order_qs = DeliveryOrder.objects.filter(pk=locked_order_id)
            self.fixed_order = order_qs.first()
            if self.fixed_order:
                self.fields["order"].initial = self.fixed_order
                self.fields["order"].widget = forms.HiddenInput()
                self.fields["driver"].label = "人工分配司机"
        else:
            order_qs = DeliveryOrder.objects.filter(
                status=DeliveryOrder.STATUS_PENDING,
                payment_status=DeliveryOrder.PAYMENT_PAID,
                auto_dispatch_status__in=[
                    DeliveryOrder.AUTO_DISPATCH_NEEDS_REVIEW,
                    DeliveryOrder.AUTO_DISPATCH_FAILED,
                    DeliveryOrder.AUTO_DISPATCH_NOT_ATTEMPTED,
                ],
            )
        self.fields["order"].queryset = order_qs.order_by("-created_at")

        driver_qs = (
            Driver.objects.filter(
                status=Driver.STATUS_AVAILABLE,
                assigned_vehicle__isnull=False,
                assigned_vehicle__status=Vehicle.STATUS_AVAILABLE,
            )
            .exclude(
                dispatch_tasks__task_status__in=[
                    DispatchTask.STATUS_DELIVERING,
                ]
            )
            .select_related("current_station__service_area", "assigned_vehicle__station__service_area")
            .distinct()
        )
        if self.instance and self.instance.pk and self.instance.driver_id:
            driver_qs = Driver.objects.filter(pk=self.instance.driver_id) | driver_qs

        if self.fixed_order:
            driver_qs = driver_qs.filter(current_station__service_area=self.fixed_order.service_area)

        self.fields["driver"].queryset = order_demo_driver_first(driver_qs)
        self.fields["driver"].help_text = "仅用于处理自动派单无法解决的异常订单；出发站点由司机固定站点自动确定。"

    def clean(self):
        cleaned = super().clean()
        if self.fixed_order:
            cleaned["order"] = self.fixed_order

        order = cleaned.get("order")
        driver = cleaned.get("driver")
        if not order or not driver:
            return cleaned

        editing_current_order = self.instance and self.instance.pk and order.pk == self.instance.order_id
        editing_current_driver = self.instance and self.instance.pk and driver.pk == self.instance.driver_id

        if self.instance and self.instance.pk and not editing_current_order:
            self.add_error("order", "已创建的派单任务不能更换订单，请为新订单重新创建派单。")

        if not editing_current_order and order.status != DeliveryOrder.STATUS_PENDING:
            self.add_error("order", "只能给待处理订单派单。")

        if not editing_current_order and order.payment_status != DeliveryOrder.PAYMENT_PAID:
            self.add_error("order", "订单支付完成后才能派单。")

        if not editing_current_driver and driver.status != Driver.STATUS_AVAILABLE:
            self.add_error("driver", "只能给未接单司机派单。")

        if not driver.assigned_vehicle:
            self.add_error("driver", "该司机尚未绑定车辆。")

        if driver.assigned_vehicle and driver.assigned_vehicle.status != Vehicle.STATUS_AVAILABLE:
            self.add_error("driver", "该司机绑定车辆当前不是可用状态，需要管理员恢复调度后才能派单。")

        if driver.current_station.service_area_id != order.service_area_id:
            self.add_error("driver", "司机固定站点必须属于订单服务区域。")

        if driver.assigned_vehicle and driver.assigned_vehicle.station_id != driver.current_station_id:
            self.add_error("driver", "司机绑定车辆必须停放在司机固定站点。")

        if driver.assigned_vehicle and driver.assigned_vehicle.station.service_area_id != order.service_area_id:
            self.add_error("driver", "司机绑定车辆必须属于订单服务区域。")

        if driver.assigned_vehicle and order.weight_kg > driver.assigned_vehicle.capacity_kg:
            self.add_error("driver", "订单重量超过该司机绑定车辆的载重上限。")

        cleaned["station"] = driver.current_station
        return cleaned
