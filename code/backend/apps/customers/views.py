from apps.accounts.models import UserProfile
from apps.accounts.roles import get_user_role
from apps.reports.crud import (
    LogisticsCreateView,
    LogisticsDeleteView,
    LogisticsDetailView,
    LogisticsListView,
    LogisticsUpdateView,
    RoleRequiredMixin,
)

from .forms import CustomerForm
from .models import Customer


FIELDS = [
    ("姓名", "name"),
    ("手机号", "phone"),
    ("城市", "city"),
    ("区县", "district"),
    ("会员等级", "get_membership_level_display"),
]


class CustomerListView(RoleRequiredMixin, LogisticsListView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Customer
    page_title = "客户管理"
    create_url_name = "customers:create"
    fields = FIELDS


class CustomerDetailView(RoleRequiredMixin, LogisticsDetailView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Customer
    page_title = "客户详情"
    fields = FIELDS + [("默认地址", "default_address"), ("创建时间", "created_at")]
    update_url_name = "customers:edit"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if get_user_role(self.request.user) == UserProfile.ROLE_ADMIN:
            context["delete_url_name"] = "customers:delete"
        return context


class CustomerCreateView(RoleRequiredMixin, LogisticsCreateView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Customer
    form_class = CustomerForm
    page_title = "新增客户"
    success_url_name = "customers:list"


class CustomerUpdateView(RoleRequiredMixin, LogisticsUpdateView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Customer
    form_class = CustomerForm
    page_title = "编辑客户"
    success_url_name = "customers:list"


class CustomerDeleteView(RoleRequiredMixin, LogisticsDeleteView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = Customer
    page_title = "删除客户"
    success_url_name = "customers:list"
    protected_message = "该客户已经有关联订单，不能删除。"
