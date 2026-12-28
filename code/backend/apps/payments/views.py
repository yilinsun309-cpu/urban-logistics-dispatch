from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone

from apps.accounts.models import UserProfile
from apps.accounts.roles import get_user_role
from apps.dispatch.services import try_auto_dispatch
from apps.reports.crud import LogisticsCreateView, LogisticsDetailView, LogisticsListView, LogisticsUpdateView

from .forms import AdminPaymentForm, CustomerPayForm, PaymentForm
from .models import Payment


FIELDS = [
    ("订单", "order"),
    ("金额", "amount"),
    ("方式", "get_method_display"),
    ("状态", "get_payment_status_display"),
    ("支付时间", "paid_at"),
]


class PaymentListView(LogisticsListView):
    model = Payment
    page_title = "支付管理"
    create_url_name = ""
    fields = FIELDS

    def get_queryset(self):
        qs = super().get_queryset()
        role = get_user_role(self.request.user)
        if role == UserProfile.ROLE_CUSTOMER:
            customer = getattr(self.request.user, "customer", None)
            return qs.filter(order__customer=customer) if customer else qs.none()
        if role == UserProfile.ROLE_DRIVER:
            return qs.none()
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if get_user_role(self.request.user) == UserProfile.ROLE_CUSTOMER:
            context["create_url_name"] = ""
            context["page_title"] = "我的支付记录"
            for obj in context["object_list"]:
                if obj.payment_status == Payment.STATUS_UNPAID:
                    obj.row_action = {"label": "去支付", "url_name": ""}
                else:
                    obj.row_action = {"label": "查看", "url_name": ""}
        return context


class PaymentDetailView(LogisticsDetailView):
    model = Payment
    page_title = "支付详情"
    fields = FIELDS + [("交易号", "transaction_no")]

    def dispatch(self, request, *args, **kwargs):
        payment = self.get_object()
        role = get_user_role(request.user)
        if role == UserProfile.ROLE_CUSTOMER:
            customer = getattr(request.user, "customer", None)
            if payment.order.customer_id != getattr(customer, "id", None):
                messages.error(request, "只能查看自己的支付记录。")
                return redirect("payments:list")
        elif role == UserProfile.ROLE_DRIVER:
            messages.error(request, "司机不能查看客户支付记录。")
            return redirect("dashboard")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        role = get_user_role(self.request.user)
        if role == UserProfile.ROLE_CUSTOMER and self.object.payment_status == Payment.STATUS_UNPAID:
            context["pay_form"] = CustomerPayForm()
            context["pay_url"] = "payments:pay"
        return context


class PaymentCreateView(LogisticsCreateView):
    model = Payment
    form_class = PaymentForm
    page_title = "新增支付记录"
    success_url_name = "payments:list"

    def dispatch(self, request, *args, **kwargs):
        messages.error(request, "支付记录由订单自动生成，不能手动创建。")
        return redirect("payments:list")

    def get_form_class(self):
        if get_user_role(self.request.user) in [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]:
            return AdminPaymentForm
        return PaymentForm

    def form_valid(self, form):
        payment = form.save(commit=False)
        if get_user_role(self.request.user) == UserProfile.ROLE_CUSTOMER:
            payment.payment_status = Payment.STATUS_PAID
            payment.paid_at = timezone.now()
        payment.save()
        return redirect(payment.get_absolute_url())


class PaymentUpdateView(LogisticsUpdateView):
    model = Payment
    form_class = AdminPaymentForm
    page_title = "编辑支付记录"
    success_url_name = "payments:list"

    def dispatch(self, request, *args, **kwargs):
        messages.error(request, "支付状态只能由客户确认支付后自动更新，不能手动编辑。")
        return redirect("payments:list")


@login_required
def pay_payment(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    role = get_user_role(request.user)
    customer = getattr(request.user, "customer", None)
    if role != UserProfile.ROLE_CUSTOMER or payment.order.customer_id != getattr(customer, "id", None):
        messages.error(request, "只能支付自己的订单。")
        return redirect("payments:list")
    if payment.payment_status != Payment.STATUS_UNPAID:
        messages.error(request, "该订单已经支付，不能重复支付。")
        return redirect(payment.get_absolute_url())
    if request.method == "POST":
        form = CustomerPayForm(request.POST)
        if form.is_valid():
            payment.method = form.cleaned_data["method"]
            payment.payment_status = Payment.STATUS_PAID
            payment.paid_at = timezone.now()
            if not payment.transaction_no:
                payment.transaction_no = f"PAY{payment.order.order_number}"
            payment.save()
            payment.order.payment_status = "paid"
            payment.order.save(update_fields=["payment_status"])
            auto_result = try_auto_dispatch(payment.order, assigned_by=request.user)
            if auto_result.assigned:
                messages.info(request, "普通订单已由系统自动派单，调度员可在自动派单记录中监控。")
            else:
                messages.info(request, f"订单已进入调度员异常审核队列：{auto_result.reason}")
            messages.success(request, f"已通过{payment.get_method_display()}支付 ¥{payment.amount}，支付成功！")
            return redirect(payment.get_absolute_url())
    return redirect(payment.get_absolute_url())
