from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone

from apps.accounts.models import UserProfile
from apps.accounts.roles import get_user_role
from apps.fleet.models import Driver, Vehicle
from apps.orders.models import DeliveryOrder
from apps.reports.crud import LogisticsCreateView, LogisticsDetailView, LogisticsListView, LogisticsUpdateView
from apps.tracking.models import OrderStatusHistory

from .forms import DispatchTaskForm, order_demo_driver_first
from .models import DispatchTask


FIELDS = [
    ("订单", "order"),
    ("司机", "driver"),
    ("车牌号", "vehicle"),
    ("出发站点", "station"),
    ("派单状态", "get_task_status_display"),
    ("派单时间", "assigned_at"),
]

DRIVER_DETAIL_FIELDS = FIELDS + [
    ("完成时间", "completed_at"),
    ("订单状态", "order.get_status_display"),
    ("支付状态", "order.get_payment_status_display"),
    ("优先级", "order.get_priority_display"),
    ("取货站点", "order.pickup_station"),
    ("收货站点", "order.delivery_station"),
    ("取货站点地址", "order.pickup_address"),
    ("收货站点地址", "order.delivery_address"),
    ("取货联系人", "order.pickup_contact_name"),
    ("取货电话", "order.pickup_contact_phone"),
    ("收货联系人", "order.delivery_contact_name"),
    ("收货电话", "order.delivery_contact_phone"),
    ("重量(kg)", "order.weight_kg"),
    ("距离(km)", "order.distance_km"),
    ("费用", "order.estimated_fee"),
    ("车辆载重(kg)", "vehicle.capacity_kg"),
]


class DispatchTaskListView(LogisticsListView):
    model = DispatchTask
    page_title = "派单中心"
    create_url_name = "dispatch:create"
    fields = FIELDS

    def get_queryset(self):
        qs = super().get_queryset().select_related(
            "order",
            "order__pickup_station",
            "order__delivery_station",
            "driver",
            "vehicle",
            "station",
        )
        role = get_user_role(self.request.user)
        if role == UserProfile.ROLE_DRIVER:
            driver = getattr(self.request.user, "driver", None)
            if not driver:
                return qs.none()
            qs = qs.filter(driver=driver)
        elif role not in [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]:
            return qs.none()
        status = self.request.GET.get("status")
        if status in [
            DispatchTask.STATUS_PENDING,
            DispatchTask.STATUS_DELIVERING,
            DispatchTask.STATUS_COMPLETED,
        ]:
            qs = qs.filter(task_status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if get_user_role(self.request.user) == UserProfile.ROLE_DRIVER:
            context["create_url_name"] = ""
            context["page_title"] = "我的派单"
            context["fields"] = [
                ("订单", "order"),
                ("出发站点", "station"),
                ("收货站点", "order.delivery_station"),
                ("重量(kg)", "order.weight_kg"),
                ("派单状态", "get_task_status_display"),
                ("派单时间", "assigned_at"),
            ]
            context["filters"] = [
                ("待接单", "dispatch:list", DispatchTask.STATUS_PENDING),
                ("配送中", "dispatch:list", DispatchTask.STATUS_DELIVERING),
                ("已送达", "dispatch:list", DispatchTask.STATUS_COMPLETED),
            ]
            context["active_filter"] = self.request.GET.get("status", "")
            for obj in context["object_list"]:
                obj.row_action = {"label": "查看详情", "url_name": ""}
        else:
            context["create_url_name"] = ""
            context["filters"] = [
                ("全部", "dispatch:list", ""),
                ("待接单", "dispatch:list", DispatchTask.STATUS_PENDING),
                ("配送中", "dispatch:list", DispatchTask.STATUS_DELIVERING),
                ("已完成", "dispatch:list", DispatchTask.STATUS_COMPLETED),
            ]
            context["active_filter"] = self.request.GET.get("status", "")
        return context


class DispatchTaskDetailView(LogisticsDetailView):
    model = DispatchTask
    page_title = "派单详情"
    fields = FIELDS + [("完成时间", "completed_at")]

    def dispatch(self, request, *args, **kwargs):
        task = self.get_object()
        role = get_user_role(request.user)
        if role == UserProfile.ROLE_DRIVER:
            driver = getattr(request.user, "driver", None)
            if task.driver_id != getattr(driver, "id", None):
                messages.error(request, "只能查看分配给自己的派单。")
                return redirect("dispatch:list")
        elif role not in [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]:
            messages.error(request, "当前身份不能查看派单。")
            return redirect("dashboard")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        role = get_user_role(self.request.user)
        driver = getattr(self.request.user, "driver", None)
        if role == UserProfile.ROLE_DRIVER and self.object.driver_id == getattr(driver, "id", None):
            context["fields"] = DRIVER_DETAIL_FIELDS
            if self.object.task_status == DispatchTask.STATUS_PENDING:
                context["task_action"] = ("确认接单并开始配送", "dispatch:accept")
                context["task_notice"] = "请先核对订单信息、联系人、站点和货物重量，再确认接单。"
            elif self.object.task_status == DispatchTask.STATUS_DELIVERING:
                context["task_action"] = ("确认已送达", "dispatch:complete")
                context["task_notice"] = "确认送达后订单会完成；如果没有其他待接单或配送中任务，司机和车辆会自动恢复可接单。"
        return context


class DispatchTaskCreateView(LogisticsCreateView):
    model = DispatchTask
    form_class = DispatchTaskForm
    page_title = "异常订单人工处理"
    success_url_name = "dispatch:list"

    def dispatch(self, request, *args, **kwargs):
        if get_user_role(request.user) not in [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]:
            messages.error(request, "只有管理员和调度员可以创建派单任务。")
            return redirect("dashboard")
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["order_id"] = self.request.GET.get("order_id")
        return kwargs

    def form_valid(self, form):
        task = form.save(commit=False)
        task.assigned_by = self.request.user
        task.task_status = DispatchTask.STATUS_PENDING
        if not task.driver.assigned_vehicle:
            messages.error(self.request, "该司机尚未绑定车辆，不能人工分配。")
            return redirect("dispatch:create")
        task.vehicle = task.driver.assigned_vehicle
        task.station = task.driver.current_station
        task.save()
        order = task.order
        old_status = order.status
        order.status = DeliveryOrder.STATUS_DISPATCHED
        order.dispatch_mode = DeliveryOrder.DISPATCH_MODE_MANUAL
        order.auto_dispatch_status = DeliveryOrder.AUTO_DISPATCH_MANUAL_HANDLED
        order.dispatch_review_reason = "调度员已人工处理"
        order.save(
            update_fields=[
                "status",
                "dispatch_mode",
                "auto_dispatch_status",
                "dispatch_review_reason",
                "estimated_fee",
                "updated_at",
            ]
        )
        OrderStatusHistory.objects.create(
            order=order,
            old_status=old_status,
            new_status=order.status,
            changed_by=self.request.user,
            remark="调度员人工处理异常订单，等待司机接单",
        )
        return super().form_valid(form)


class DispatchTaskUpdateView(LogisticsUpdateView):
    model = DispatchTask
    form_class = DispatchTaskForm
    page_title = "编辑派单任务"
    success_url_name = "dispatch:list"

    def dispatch(self, request, *args, **kwargs):
        if get_user_role(request.user) not in [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]:
            messages.error(request, "只有管理员和调度员可以编辑派单任务。")
            return redirect("dashboard")
        task = self.get_object()
        if task.task_status != DispatchTask.STATUS_PENDING:
            messages.error(request, "司机接单后不能再编辑派单，请走重新派单流程。")
            return redirect(task.get_absolute_url())
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        old_task = self.get_object()
        old_driver = old_task.driver
        task = form.save(commit=False)
        task.assigned_by = self.request.user
        task.task_status = DispatchTask.STATUS_PENDING
        task.vehicle = task.driver.assigned_vehicle
        task.station = task.driver.current_station
        task.save()
        task.order.dispatch_mode = DeliveryOrder.DISPATCH_MODE_MANUAL
        task.order.auto_dispatch_status = DeliveryOrder.AUTO_DISPATCH_NOT_ATTEMPTED
        task.order.dispatch_review_reason = ""
        task.order.save(update_fields=["dispatch_mode", "auto_dispatch_status", "dispatch_review_reason", "estimated_fee", "updated_at"])

        if old_driver_id := getattr(old_driver, "id", None):
            if old_driver_id != task.driver_id and not old_driver.dispatch_tasks.exclude(pk=task.pk).filter(
                task_status__in=[
                    DispatchTask.STATUS_PENDING,
                    DispatchTask.STATUS_DELIVERING,
                ]
            ).exists():
                old_driver.status = Driver.STATUS_AVAILABLE
                old_driver.save(update_fields=["status"])

        if not task.driver.dispatch_tasks.filter(task_status=DispatchTask.STATUS_DELIVERING).exists():
            task.driver.status = Driver.STATUS_AVAILABLE
            task.driver.save(update_fields=["status"])
        messages.success(self.request, "派单已更新，司机和车辆状态已同步。")
        return redirect(task.get_absolute_url())


@login_required
def get_drivers_by_area(request):
    order_id = request.GET.get("order_id")
    if not order_id:
        return JsonResponse({"drivers": []})
    try:
        order = DeliveryOrder.objects.select_related("service_area").get(pk=order_id)
    except DeliveryOrder.DoesNotExist:
        return JsonResponse({"drivers": []})
    drivers = Driver.objects.filter(
        status=Driver.STATUS_AVAILABLE,
        assigned_vehicle__isnull=False,
        current_station__service_area=order.service_area,
        assigned_vehicle__status=Vehicle.STATUS_AVAILABLE,
    ).exclude(
        dispatch_tasks__task_status__in=[
            DispatchTask.STATUS_DELIVERING,
        ]
    ).select_related("assigned_vehicle").distinct().order_by("name")
    drivers = order_demo_driver_first(drivers)
    data = [
        {
            "id": d.pk,
            "name": d.name,
            "plate": d.assigned_vehicle.plate_number if d.assigned_vehicle else "无车辆",
            "station": str(d.current_station),
        }
        for d in drivers
    ]
    return JsonResponse({"drivers": data})


@login_required
def accept_task(request, pk):
    if request.method != "POST":
        return redirect("dispatch:detail", pk=pk)
    task = get_object_or_404(DispatchTask, pk=pk)
    driver = getattr(request.user, "driver", None)
    if get_user_role(request.user) != UserProfile.ROLE_DRIVER or task.driver_id != getattr(driver, "id", None):
        messages.error(request, "只能接受分配给自己的派单。")
        return redirect("dispatch:list")
    if task.task_status != DispatchTask.STATUS_PENDING:
        messages.error(request, "该派单当前不能接单。")
        return redirect(task.get_absolute_url())
    if task.order.payment_status != DeliveryOrder.PAYMENT_PAID or task.order.status != DeliveryOrder.STATUS_DISPATCHED:
        messages.error(request, "订单必须处于已支付、已派单状态，司机才能接单。")
        return redirect(task.get_absolute_url())
    if task.vehicle.status != Vehicle.STATUS_AVAILABLE:
        messages.error(request, "车辆当前不是可用状态，需要管理员恢复调度后才能接单。")
        return redirect(task.get_absolute_url())
    if task.order.weight_kg > task.vehicle.capacity_kg:
        messages.error(request, "订单重量超过车辆载重上限，不能接单。")
        return redirect(task.get_absolute_url())
    task.task_status = DispatchTask.STATUS_DELIVERING
    task.accepted_at = timezone.now()
    task.save(update_fields=["task_status", "accepted_at"])
    old_status = task.order.status
    task.order.status = DeliveryOrder.STATUS_DELIVERING
    task.order.save(update_fields=["status", "estimated_fee", "updated_at"])
    task.driver.status = Driver.STATUS_DELIVERING
    task.driver.save(update_fields=["status"])
    task.vehicle.status = Vehicle.STATUS_IN_USE
    task.vehicle.save(update_fields=["status"])
    OrderStatusHistory.objects.create(
        order=task.order,
        old_status=old_status,
        new_status=task.order.status,
        changed_by=request.user,
        remark="司机接单，订单进入配送中",
    )
    messages.success(request, "接单成功，订单进入配送中。请按订单详情执行配送。")
    return redirect(task.get_absolute_url())


@login_required
def complete_task(request, pk):
    if request.method != "POST":
        return redirect("dispatch:detail", pk=pk)
    task = get_object_or_404(DispatchTask, pk=pk)
    driver = getattr(request.user, "driver", None)
    if get_user_role(request.user) != UserProfile.ROLE_DRIVER or task.driver_id != getattr(driver, "id", None):
        messages.error(request, "只能完成自己的派单。")
        return redirect("dispatch:list")
    if task.task_status != DispatchTask.STATUS_DELIVERING:
        messages.error(request, "只有配送中的订单才能确认已送达。")
        return redirect(task.get_absolute_url())
    if task.order.status != DeliveryOrder.STATUS_DELIVERING:
        messages.error(request, "订单必须处于配送中状态，才能确认送达。")
        return redirect(task.get_absolute_url())
    task.task_status = DispatchTask.STATUS_COMPLETED
    task.completed_at = timezone.now()
    task.save(update_fields=["task_status", "completed_at"])
    old_status = task.order.status
    task.order.status = DeliveryOrder.STATUS_DELIVERED
    task.order.save(update_fields=["status", "estimated_fee", "updated_at"])
    has_delivering_tasks = DispatchTask.objects.filter(
        driver=task.driver,
        task_status=DispatchTask.STATUS_DELIVERING,
    ).exists()
    has_pending_tasks = DispatchTask.objects.filter(
        driver=task.driver,
        task_status=DispatchTask.STATUS_PENDING,
    ).exists()
    if not has_delivering_tasks:
        task.vehicle.status = Vehicle.STATUS_AVAILABLE
        task.vehicle.save(update_fields=["status"])

    if not has_delivering_tasks and not has_pending_tasks:
        task.driver.status = Driver.STATUS_AVAILABLE
        task.driver.save(update_fields=["status"])
        restore_message = "司机和车辆已自动恢复为可接单状态。"
        restore_remark = "司机确认已送达，司机和车辆自动恢复可接单"
    elif not has_delivering_tasks and has_pending_tasks:
        task.driver.status = Driver.STATUS_AVAILABLE
        task.driver.save(update_fields=["status"])
        restore_message = "车辆已恢复可用，司机还有待接单任务，可继续接下一单。"
        restore_remark = "司机确认已送达，车辆恢复可用，司机继续处理待接单任务"
    else:
        restore_message = "该司机仍有配送中任务，完成全部配送后会自动恢复调度状态。"
        restore_remark = "司机确认已送达，仍有配送中任务"
    OrderStatusHistory.objects.create(
        order=task.order,
        old_status=old_status,
        new_status=task.order.status,
        changed_by=request.user,
        remark=restore_remark,
    )
    messages.success(request, f"订单已送达，任务已完成。{restore_message}")
    return redirect(task.get_absolute_url())
