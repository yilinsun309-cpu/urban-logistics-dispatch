from django.contrib import messages
from django.db.models import Case, When, Value, IntegerField
from django.http import JsonResponse
from django.urls import reverse
from django.shortcuts import redirect

from apps.accounts.models import UserProfile
from apps.accounts.roles import get_user_role
from apps.payments.models import Payment
from apps.reports.crud import (
    LogisticsCreateView,
    LogisticsDeleteView,
    LogisticsDetailView,
    LogisticsListView,
    LogisticsUpdateView,
)
from apps.tracking.models import OrderStatusHistory

from .forms import DeliveryOrderForm, OrderItemForm
from .models import DeliveryOrder, OrderItem
from apps.stations.models import Station


ORDER_FIELDS = [
    ("订单号", "order_number"),
    ("客户", "customer"),
    ("优先级", "get_priority_display"),
    ("状态", "get_status_display"),
    ("支付状态", "get_payment_status_display"),
    ("距离(km)", "distance_km"),
    ("费用", "estimated_fee"),
    ("创建时间", "created_at"),
]

DISPATCH_REVIEW_FIELDS = [
    ("派单方式", "get_dispatch_mode_display"),
    ("自动派单状态", "get_auto_dispatch_status_display"),
    ("审核原因", "dispatch_review_reason"),
]

DISPATCH_SORT = Case(
    When(status=DeliveryOrder.STATUS_PENDING, payment_status=DeliveryOrder.PAYMENT_PAID, then=Value(0)),
    When(status=DeliveryOrder.STATUS_DISPATCHED, then=Value(1)),
    When(status=DeliveryOrder.STATUS_DELIVERING, then=Value(2)),
    When(status=DeliveryOrder.STATUS_PENDING, payment_status=DeliveryOrder.PAYMENT_UNPAID, then=Value(3)),
    When(status=DeliveryOrder.STATUS_DELIVERED, then=Value(4)),
    default=Value(5),
    output_field=IntegerField(),
)

PRIORITY_SORT = Case(
    When(priority=DeliveryOrder.PRIORITY_EXPRESS, then=Value(0)),
    When(priority=DeliveryOrder.PRIORITY_URGENT, then=Value(1)),
    default=Value(2),
    output_field=IntegerField(),
)


class DeliveryOrderListView(LogisticsListView):
    model = DeliveryOrder
    page_title = "订单管理"
    create_url_name = "orders:create"
    fields = ORDER_FIELDS
    paginate_by = 100

    def get_queryset(self):
        qs = super().get_queryset()
        role = get_user_role(self.request.user)
        if role == UserProfile.ROLE_CUSTOMER:
            customer = getattr(self.request.user, "customer", None)
            return qs.filter(customer=customer).order_by("-created_at") if customer else qs.none()
        if role == UserProfile.ROLE_DRIVER:
            driver = getattr(self.request.user, "driver", None)
            return qs.filter(dispatch_task__driver=driver).order_by(PRIORITY_SORT, "-created_at") if driver else qs.none()
        status = self.request.GET.get("status")
        if status == "needs_review":
            qs = qs.filter(
                status=DeliveryOrder.STATUS_PENDING,
                payment_status=DeliveryOrder.PAYMENT_PAID,
                auto_dispatch_status__in=[
                    DeliveryOrder.AUTO_DISPATCH_NEEDS_REVIEW,
                    DeliveryOrder.AUTO_DISPATCH_FAILED,
                    DeliveryOrder.AUTO_DISPATCH_NOT_ATTEMPTED,
                ],
            )
        elif status == "auto_assigned":
            qs = qs.filter(auto_dispatch_status=DeliveryOrder.AUTO_DISPATCH_ASSIGNED)
        elif status:
            qs = qs.filter(status=status)
        return qs.order_by(DISPATCH_SORT, "-created_at", PRIORITY_SORT)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        role = get_user_role(self.request.user)
        if role == UserProfile.ROLE_DRIVER:
            context["create_url_name"] = ""
            context["page_title"] = "我的配送订单"
        elif role == UserProfile.ROLE_CUSTOMER:
            context["page_title"] = "我的订单"
        if role not in [UserProfile.ROLE_DRIVER, UserProfile.ROLE_CUSTOMER]:
            context["fields"] = ORDER_FIELDS + DISPATCH_REVIEW_FIELDS
            context["filters"] = [
                ("异常审核", "orders:list", "needs_review"),
                ("自动派单", "orders:list", "auto_assigned"),
                ("未派单", "orders:list", DeliveryOrder.STATUS_PENDING),
                ("配送中", "orders:list", DeliveryOrder.STATUS_DELIVERING),
                ("已送达", "orders:list", DeliveryOrder.STATUS_DELIVERED),
            ]
            context["active_filter"] = self.request.GET.get("status", "")
            for obj in context["object_list"]:
                needs_manual_handling = obj.auto_dispatch_status in [
                    DeliveryOrder.AUTO_DISPATCH_NEEDS_REVIEW,
                    DeliveryOrder.AUTO_DISPATCH_FAILED,
                    DeliveryOrder.AUTO_DISPATCH_NOT_ATTEMPTED,
                ]
                if obj.status == DeliveryOrder.STATUS_PENDING and obj.payment_status == DeliveryOrder.PAYMENT_PAID and needs_manual_handling:
                    obj.row_action = {"label": "人工处理", "href": f"{reverse('dispatch:create')}?order_id={obj.pk}"}
                elif obj.status == DeliveryOrder.STATUS_PENDING:
                    obj.row_action = {"label": "待支付", "url_name": ""}
                else:
                    obj.row_action = {"label": "查看", "url_name": ""}
        return context


class DeliveryOrderDetailView(LogisticsDetailView):
    model = DeliveryOrder
    page_title = "订单详情"
    fields = ORDER_FIELDS + [
        ("取货站点", "pickup_station"),
        ("取货站点地址", "pickup_address"),
        ("收货站点", "delivery_station"),
        ("收货站点地址", "delivery_address"),
        ("支付状态", "get_payment_status_display"),
    ] + DISPATCH_REVIEW_FIELDS

    def dispatch(self, request, *args, **kwargs):
        order = self.get_object()
        role = get_user_role(request.user)
        if role == UserProfile.ROLE_CUSTOMER:
            customer = getattr(request.user, "customer", None)
            if order.customer_id != getattr(customer, "id", None):
                messages.error(request, "只能查看自己的订单。")
                return redirect("orders:list")
        elif role == UserProfile.ROLE_DRIVER:
            driver = getattr(request.user, "driver", None)
            if not hasattr(order, "dispatch_task") or order.dispatch_task.driver_id != getattr(driver, "id", None):
                messages.error(request, "只能查看分配给自己的配送订单。")
                return redirect("orders:list")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        role = get_user_role(self.request.user)
        payment = getattr(self.object, "payment", None)
        if role == UserProfile.ROLE_CUSTOMER and payment and payment.payment_status == Payment.STATUS_UNPAID:
            context["detail_action"] = {"label": "去支付", "href": payment.get_absolute_url()}
            context["order_notice"] = {
                "title": "订单已保存，等待支付",
                "text": f"订单 {self.object.order_number} 已创建成功。请点击“去支付”完成支付，支付后调度员才能为该订单派单。",
                "action_label": "去支付",
                "action_href": payment.get_absolute_url(),
            }
        can_change = (
            self.object.status == DeliveryOrder.STATUS_PENDING
            and self.object.payment_status == DeliveryOrder.PAYMENT_UNPAID
            and role != UserProfile.ROLE_DRIVER
            and not hasattr(self.object, "dispatch_task")
        )
        if can_change:
            context["update_url_name"] = "orders:edit"
            context["delete_url_name"] = "orders:delete"
        return context


class DeliveryOrderCreateView(LogisticsCreateView):
    model = DeliveryOrder
    form_class = DeliveryOrderForm
    page_title = "创建订单"
    success_url_name = "orders:list"

    def dispatch(self, request, *args, **kwargs):
        if get_user_role(request.user) == UserProfile.ROLE_DRIVER:
            messages.error(request, "司机不能创建客户订单。")
            return redirect("orders:list")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["fee_hint"] = True
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        order = form.save(commit=False)
        if get_user_role(self.request.user) == UserProfile.ROLE_CUSTOMER:
            customer = getattr(self.request.user, "customer", None)
            if not customer:
                messages.error(self.request, "当前账号没有客户档案，不能创建订单。")
                return redirect("dashboard")
            order.customer = customer
        if order.pickup_station:
            order.service_area = order.pickup_station.service_area
        order.status = DeliveryOrder.STATUS_PENDING
        order.payment_status = DeliveryOrder.PAYMENT_UNPAID
        order.save()
        Payment.objects.get_or_create(
            order=order,
            defaults={
                "amount": order.estimated_fee,
                "method": "",
                "payment_status": Payment.STATUS_UNPAID,
                "transaction_no": None,
            },
        )
        OrderStatusHistory.objects.create(
            order=order,
            old_status="",
            new_status=order.status,
            changed_by=self.request.user,
            remark="客户创建订单",
        )
        messages.success(self.request, f"订单 {order.order_number} 创建成功，请前往支付页面完成支付。")
        return redirect(order.get_absolute_url())

    def form_invalid(self, form):
        messages.error(self.request, "订单未保存，请检查页面中的红色错误提示后重新提交。")
        return super().form_invalid(form)


class DeliveryOrderUpdateView(LogisticsUpdateView):
    model = DeliveryOrder
    form_class = DeliveryOrderForm
    page_title = "编辑订单"
    success_url_name = "orders:list"

    def dispatch(self, request, *args, **kwargs):
        order = self.get_object()
        role = get_user_role(request.user)
        if role == UserProfile.ROLE_CUSTOMER:
            customer = getattr(request.user, "customer", None)
            if order.customer_id != getattr(customer, "id", None) or order.status != DeliveryOrder.STATUS_PENDING:
                messages.error(request, "客户只能修改自己尚未派单的订单。")
                return redirect("orders:list")
        elif role == UserProfile.ROLE_DRIVER:
            messages.error(request, "司机不能编辑订单基础信息。")
            return redirect("orders:list")
        if order.status != DeliveryOrder.STATUS_PENDING:
            messages.error(request, "只有尚未派单的订单可以修改。")
            return redirect("orders:list")
        if order.payment_status == DeliveryOrder.PAYMENT_PAID:
            messages.error(request, "已支付订单不能修改费用相关信息。")
            return redirect("orders:list")
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        Payment.objects.filter(order=self.object, payment_status=Payment.STATUS_UNPAID).update(amount=self.object.estimated_fee)
        messages.success(self.request, "订单已更新，未支付费用已重新计算。")
        return response


class DeliveryOrderDeleteView(LogisticsDeleteView):
    model = DeliveryOrder
    page_title = "删除订单"
    success_url_name = "orders:list"
    protected_message = "该订单已经进入支付或配送流程，不能删除。"

    def dispatch(self, request, *args, **kwargs):
        order = self.get_object()
        role = get_user_role(request.user)
        customer = getattr(request.user, "customer", None)
        is_owner = order.customer_id == getattr(customer, "id", None)
        if role == UserProfile.ROLE_DRIVER:
            messages.error(request, "司机不能删除订单。")
            return redirect("orders:list")
        if role == UserProfile.ROLE_CUSTOMER and not is_owner:
            messages.error(request, "只能删除自己的订单。")
            return redirect("orders:list")
        if order.status != DeliveryOrder.STATUS_PENDING or order.payment_status != DeliveryOrder.PAYMENT_UNPAID:
            messages.error(request, "只有未支付且未派单的订单可以删除。")
            return redirect(order.get_absolute_url())
        if hasattr(order, "dispatch_task"):
            messages.error(request, "已经生成派单任务的订单不能删除。")
            return redirect(order.get_absolute_url())
        return super().dispatch(request, *args, **kwargs)


class OrderItemCreateView(LogisticsCreateView):
    model = OrderItem
    form_class = OrderItemForm
    page_title = "新增订单物品"
    success_url_name = "orders:list"

    def dispatch(self, request, *args, **kwargs):
        if get_user_role(request.user) == UserProfile.ROLE_DRIVER:
            messages.error(request, "司机不能新增订单物品。")
            return redirect("orders:list")
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs


def estimate_order_fee(request):
    pickup_id = request.GET.get("pickup_station")
    delivery_id = request.GET.get("delivery_station")
    weight = request.GET.get("weight_kg")
    priority = request.GET.get("priority") or DeliveryOrder.PRIORITY_NORMAL
    if not pickup_id or not delivery_id or not weight:
        return JsonResponse({"ready": False})
    try:
        pickup = Station.objects.select_related("service_area").get(pk=pickup_id)
        delivery = Station.objects.select_related("service_area").get(pk=delivery_id)
        distance = DeliveryOrder.estimate_distance(pickup, delivery)
        fee = DeliveryOrder.calculate_fee(distance, weight, priority)
    except (Station.DoesNotExist, ValueError):
        return JsonResponse({"ready": False})
    return JsonResponse(
        {
            "ready": True,
            "distance_km": str(distance),
            "estimated_fee": str(fee),
        }
    )
