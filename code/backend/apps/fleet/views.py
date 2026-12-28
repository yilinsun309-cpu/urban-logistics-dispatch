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

from .forms import DriverForm
from .models import Driver, Vehicle


DRIVER_FIELDS = [
    ("姓名", "name"),
    ("手机号", "phone"),
    ("绑定车牌", "assigned_vehicle"),
    ("接单状态", "get_status_display"),
    ("站点", "current_station"),
]

DRIVER_DETAIL_FIELDS = DRIVER_FIELDS + [
    ("驾驶证号", "license_no"),
    ("评分", "rating"),
    ("绑定车辆", "assigned_vehicle"),
]


class DriverListView(RoleRequiredMixin, LogisticsListView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Driver
    page_title = "司机与车辆管理"
    create_url_name = "fleet:driver_create"
    fields = DRIVER_FIELDS

    def get_queryset(self):
        qs = super().get_queryset().select_related("assigned_vehicle", "current_station")
        status = self.request.GET.get("status")
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filters"] = [
            ("全部", "fleet:drivers", ""),
            ("未接单", "fleet:drivers", "available"),
            ("已派单", "fleet:drivers", "assigned"),
            ("派送中", "fleet:drivers", "delivering"),
        ]
        context["active_filter"] = self.request.GET.get("status", "")
        return context


class DriverDetailView(RoleRequiredMixin, LogisticsDetailView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Driver
    page_title = "司机详情"
    fields = DRIVER_DETAIL_FIELDS
    update_url_name = "fleet:driver_edit"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if get_user_role(self.request.user) == UserProfile.ROLE_ADMIN:
            context["delete_url_name"] = "fleet:driver_delete"
        return context


class DriverCreateView(RoleRequiredMixin, LogisticsCreateView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = Driver
    form_class = DriverForm
    page_title = "新增司机"
    success_url_name = "fleet:drivers"

    def form_valid(self, form):
        driver = form.save(commit=False)
        plate = form.cleaned_data["plate_number"]
        vehicle, _ = Vehicle.objects.get_or_create(
            plate_number=plate,
            defaults={
                "vehicle_type": form.cleaned_data["vehicle_type"],
                "capacity_kg": form.cleaned_data["capacity_kg"],
                "station": driver.current_station,
                "status": form.cleaned_data["vehicle_status"],
            },
        )
        vehicle.status = form.cleaned_data["vehicle_status"]
        vehicle.save(update_fields=["status"])
        driver.assigned_vehicle = vehicle
        driver.save()
        return super().form_valid(form)


class DriverUpdateView(RoleRequiredMixin, LogisticsUpdateView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Driver
    form_class = DriverForm
    page_title = "编辑司机"
    success_url_name = "fleet:drivers"

    def form_valid(self, form):
        driver = form.save(commit=False)
        plate = form.cleaned_data["plate_number"]
        vehicle = driver.assigned_vehicle
        if vehicle:
            vehicle.plate_number = plate
            vehicle.vehicle_type = form.cleaned_data["vehicle_type"]
            vehicle.capacity_kg = form.cleaned_data["capacity_kg"]
            vehicle.status = form.cleaned_data["vehicle_status"]
            vehicle.station = driver.current_station
            vehicle.save()
        else:
            vehicle, _ = Vehicle.objects.get_or_create(
                plate_number=plate,
                defaults={
                    "vehicle_type": form.cleaned_data["vehicle_type"],
                    "capacity_kg": form.cleaned_data["capacity_kg"],
                    "station": driver.current_station,
                    "status": form.cleaned_data["vehicle_status"],
                },
            )
            vehicle.status = form.cleaned_data["vehicle_status"]
            vehicle.save(update_fields=["status"])
            driver.assigned_vehicle = vehicle
        driver.save()
        return super().form_valid(form)


class DriverDeleteView(RoleRequiredMixin, LogisticsDeleteView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = Driver
    page_title = "删除司机"
    success_url_name = "fleet:drivers"
    protected_message = "该司机已经有关联派单任务，不能删除。"
