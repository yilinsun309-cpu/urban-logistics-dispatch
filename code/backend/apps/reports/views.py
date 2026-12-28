from datetime import datetime, time, timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.models import UserProfile
from apps.accounts.roles import get_user_role
from apps.customers.models import Customer
from apps.dispatch.models import DispatchTask
from apps.fleet.models import Driver, Vehicle
from apps.orders.models import DeliveryOrder
from apps.payments.models import Payment


def _money(value):
    return value or 0


@login_required
def dashboard(request):
    today = timezone.localdate()
    day_start = timezone.make_aware(datetime.combine(today, time.min))
    day_end = day_start + timedelta(days=1)
    role = get_user_role(request.user)
    title = "运营仪表盘"
    intro = "查看全系统订单、运力、支付和异常情况。"
    quick_actions = []
    order_status_data = None
    area_order_data = None
    revenue_dates = None
    revenue_values = None
    daily_order_dates = None
    daily_order_counts = None

    if role == UserProfile.ROLE_ADMIN:
        cards = [
            ("订单总数", DeliveryOrder.objects.count(), "orders"),
            ("今日订单", DeliveryOrder.objects.filter(created_at__gte=day_start, created_at__lt=day_end).count(), "today"),
            ("已完成订单", DeliveryOrder.objects.filter(status=DeliveryOrder.STATUS_DELIVERED).count(), "done"),
            ("司机数量", Driver.objects.count(), "drivers"),
            ("车辆数量", Vehicle.objects.count(), "vehicles"),
            ("总收入", f"¥{_money(Payment.objects.filter(payment_status=Payment.STATUS_PAID).aggregate(total=Sum('amount'))['total'])}", "revenue"),
            ("客户数量", Customer.objects.count(), "customers"),
        ]
        quick_actions = [
            ("客户管理", "customers:list"),
            ("订单管理", "orders:list"),
            ("派单中心", "dispatch:list"),
            ("司机管理", "fleet:drivers"),
            ("Django Admin", "admin:index"),
        ]
        status_rows = DeliveryOrder.objects.values("status").annotate(count=Count("id"))
        order_status_data = {
            "labels": [dict(DeliveryOrder.STATUS_CHOICES).get(r["status"], r["status"]) for r in status_rows],
            "counts": [r["count"] for r in status_rows],
        }
        area_rows = (
            DeliveryOrder.objects.values("service_area__city", "service_area__district", "service_area__name")
            .annotate(count=Count("id"))
            .order_by("-count")[:8]
        )
        area_order_data = {
            "labels": [
                f"{r['service_area__city'] or ''}{r['service_area__district'] or ''}-{r['service_area__name'] or '未知'}"
                for r in area_rows
            ],
            "counts": [r["count"] for r in area_rows],
        }
        start_date = today - timedelta(days=29)
        start_dt = timezone.make_aware(datetime.combine(start_date, time.min))
        revenue_map = {}
        for paid_at, amount in Payment.objects.filter(
            payment_status=Payment.STATUS_PAID,
            paid_at__gte=start_dt,
        ).values_list("paid_at", "amount"):
            if not paid_at:
                continue
            day = timezone.localtime(paid_at).date()
            revenue_map[day] = revenue_map.get(day, 0) + float(amount)
        revenue_dates = [(start_date + timedelta(days=i)).strftime("%m-%d") for i in range(30)]
        revenue_values = [revenue_map.get(start_date + timedelta(days=i), 0) for i in range(30)]

        order_map = {}
        for created_at in DeliveryOrder.objects.filter(created_at__gte=start_dt).values_list("created_at", flat=True):
            day = timezone.localtime(created_at).date()
            order_map[day] = order_map.get(day, 0) + 1
        daily_order_dates = [(start_date + timedelta(days=i)).strftime("%m-%d") for i in range(30)]
        daily_order_counts = [order_map.get(start_date + timedelta(days=i), 0) for i in range(30)]

    elif role == UserProfile.ROLE_DISPATCHER:
        title = "调度员工作台"
        intro = "调度员负责把未派单订单分配给当前未接单司机，并跟进配送中和已送达订单。"
        cards = [
            ("未派单订单", DeliveryOrder.objects.filter(status=DeliveryOrder.STATUS_PENDING).count(), "pending"),
            ("配送中订单", DeliveryOrder.objects.filter(status=DeliveryOrder.STATUS_DELIVERING).count(), "delivering"),
            ("已送达订单", DeliveryOrder.objects.filter(status=DeliveryOrder.STATUS_DELIVERED).count(), "delivered"),
            ("可派司机", Driver.objects.filter(status=Driver.STATUS_AVAILABLE).count(), "drivers"),
        ]
        quick_actions = [
            ("订单管理", "orders:list"),
        ]
    elif role == UserProfile.ROLE_DRIVER:
        title = "司机任务台"
        intro = "查看分配给自己的配送任务和订单状态。"
        driver = getattr(request.user, "driver", None)
        tasks = DispatchTask.objects.filter(driver=driver) if driver else DispatchTask.objects.none()
        cards = [
            ("我的任务", tasks.count(), "my_tasks"),
            ("待接单", tasks.filter(task_status=DispatchTask.STATUS_PENDING).count(), "pending"),
            ("配送中", tasks.filter(task_status=DispatchTask.STATUS_DELIVERING).count(), "delivering"),
            ("已完成", tasks.filter(task_status=DispatchTask.STATUS_COMPLETED).count(), "completed"),
        ]
        quick_actions = [
            ("待接单", "dispatch:list"),
            ("配送中", "dispatch:list"),
            ("已送达", "dispatch:list"),
        ]
    else:
        title = "客户中心"
        intro = "查看自己的配送订单、支付状态和配送进度。"
        customer = getattr(request.user, "customer", None)
        orders = DeliveryOrder.objects.filter(customer=customer) if customer else DeliveryOrder.objects.none()
        cards = [
            ("我的订单", orders.count(), "my_orders"),
            ("待处理", orders.filter(status=DeliveryOrder.STATUS_PENDING).count(), "pending"),
            ("配送中", orders.filter(status=DeliveryOrder.STATUS_DELIVERING).count(), "delivering"),
            ("已送达", orders.filter(status=DeliveryOrder.STATUS_DELIVERED).count(), "delivered"),
            ("未支付", orders.filter(payment_status=DeliveryOrder.PAYMENT_UNPAID).count(), "unpaid"),
        ]
        quick_actions = [
            ("创建订单", "orders:create"),
            ("我的订单", "orders:list"),
            ("支付记录", "payments:list"),
        ]

    return render(
        request,
        "dashboard.html",
        {
            "dashboard_title": title,
            "dashboard_intro": intro,
            "cards": cards,
            "quick_actions": quick_actions,
            "order_status_data": order_status_data,
            "area_order_data": area_order_data,
            "revenue_dates": revenue_dates,
            "revenue_values": revenue_values,
            "daily_order_dates": daily_order_dates,
            "daily_order_counts": daily_order_counts,
        },
    )
