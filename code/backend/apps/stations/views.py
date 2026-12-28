from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Case, IntegerField, Value, When

from apps.accounts.models import UserProfile
from apps.accounts.roles import get_user_role
from apps.fleet.models import Driver
from apps.reports.crud import (
    LogisticsCreateView,
    LogisticsDeleteView,
    LogisticsDetailView,
    LogisticsListView,
    LogisticsUpdateView,
    RoleRequiredMixin,
)

from .forms import ServiceAreaForm, StationForm
from .models import ServiceArea, Station


DEMO_DRIVER_USERNAME = "driver"


def get_demo_driver_station():
    driver = (
        Driver.objects.filter(user__username=DEMO_DRIVER_USERNAME)
        .select_related("current_station__service_area")
        .first()
    )
    return driver.current_station if driver else None


def move_value_first(values, preferred):
    values = list(values)
    if preferred in values:
        values.remove(preferred)
        values.insert(0, preferred)
    return values


def order_demo_station_first(queryset, exclude_station_id=None):
    demo_station = get_demo_driver_station()
    if exclude_station_id:
        queryset = queryset.exclude(pk=exclude_station_id)
    if not demo_station:
        return queryset.order_by("name")
    return queryset.annotate(
        demo_station_rank=Case(
            When(pk=demo_station.pk, then=Value(0)),
            When(service_area_id=demo_station.service_area_id, then=Value(1)),
            default=Value(2),
            output_field=IntegerField(),
        )
    ).order_by("demo_station_rank", "name")


@login_required
def get_stations_by_area(request):
    area_id = request.GET.get("area_id")
    if not area_id:
        return JsonResponse({"stations": []})
    exclude_station_id = request.GET.get("exclude_station")
    stations = order_demo_station_first(
        Station.objects.filter(service_area_id=area_id, status="active"),
        exclude_station_id=exclude_station_id,
    )
    data = [{"id": s.pk, "name": s.name, "address": s.address} for s in stations]
    return JsonResponse({"stations": data})


@login_required
def get_cities(request):
    cities = list(ServiceArea.objects.filter(
        status="active",
        stations__status="active",
    ).values_list("city", flat=True).distinct().order_by("city"))
    demo_station = get_demo_driver_station()
    if demo_station:
        cities = move_value_first(cities, demo_station.service_area.city)
    return JsonResponse({"cities": cities})


@login_required
def get_districts(request):
    city = request.GET.get("city")
    if not city:
        return JsonResponse({"districts": []})
    districts = list(ServiceArea.objects.filter(
        status="active", city=city, stations__status="active",
    ).values_list("district", flat=True).distinct().order_by("district"))
    demo_station = get_demo_driver_station()
    if demo_station and city == demo_station.service_area.city:
        districts = move_value_first(districts, demo_station.service_area.district)
    return JsonResponse({"districts": list(districts)})


@login_required
def get_stations_by_city_district(request):
    city = request.GET.get("city")
    district = request.GET.get("district")
    if not city or not district:
        return JsonResponse({"stations": []})
    exclude_station_id = request.GET.get("exclude_station")
    stations = order_demo_station_first(
        Station.objects.filter(
            status="active",
            service_area__city=city,
            service_area__district=district,
        ).select_related("service_area"),
        exclude_station_id=exclude_station_id,
    )
    data = [{"id": s.pk, "name": s.name, "address": s.address, "area_id": s.service_area_id} for s in stations]
    return JsonResponse({"stations": data})


AREA_FIELDS = [("名称", "name"), ("城市", "city"), ("区县", "district"), ("状态", "get_status_display")]
STATION_FIELDS = [("名称", "name"), ("区域", "service_area"), ("经理", "manager_name"), ("电话", "phone"), ("状态", "get_status_display")]


class ServiceAreaListView(RoleRequiredMixin, LogisticsListView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = ServiceArea
    page_title = "服务区域"
    create_url_name = "stations:area_create"
    fields = AREA_FIELDS


class ServiceAreaDetailView(RoleRequiredMixin, LogisticsDetailView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = ServiceArea
    page_title = "服务区域详情"
    fields = AREA_FIELDS + [("说明", "description")]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if get_user_role(self.request.user) == UserProfile.ROLE_ADMIN:
            context["update_url_name"] = "stations:area_edit"
            context["delete_url_name"] = "stations:area_delete"
        return context


class ServiceAreaCreateView(RoleRequiredMixin, LogisticsCreateView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = ServiceArea
    form_class = ServiceAreaForm
    page_title = "新增服务区域"
    success_url_name = "stations:areas"


class ServiceAreaUpdateView(RoleRequiredMixin, LogisticsUpdateView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = ServiceArea
    form_class = ServiceAreaForm
    page_title = "编辑服务区域"
    success_url_name = "stations:areas"


class ServiceAreaDeleteView(RoleRequiredMixin, LogisticsDeleteView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = ServiceArea
    page_title = "删除服务区域"
    success_url_name = "stations:areas"
    protected_message = "该服务区域已经有关联站点或订单，不能删除。"


class StationListView(RoleRequiredMixin, LogisticsListView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Station
    page_title = "配送站点"
    create_url_name = "stations:station_create"
    fields = STATION_FIELDS


class StationDetailView(RoleRequiredMixin, LogisticsDetailView):
    allowed_roles = [UserProfile.ROLE_ADMIN, UserProfile.ROLE_DISPATCHER]
    model = Station
    page_title = "配送站点详情"
    fields = STATION_FIELDS + [("地址", "address")]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if get_user_role(self.request.user) == UserProfile.ROLE_ADMIN:
            context["update_url_name"] = "stations:station_edit"
            context["delete_url_name"] = "stations:station_delete"
        return context


class StationCreateView(RoleRequiredMixin, LogisticsCreateView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = Station
    form_class = StationForm
    page_title = "新增配送站点"
    success_url_name = "stations:stations"


class StationUpdateView(RoleRequiredMixin, LogisticsUpdateView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = Station
    form_class = StationForm
    page_title = "编辑配送站点"
    success_url_name = "stations:stations"


class StationDeleteView(RoleRequiredMixin, LogisticsDeleteView):
    allowed_roles = [UserProfile.ROLE_ADMIN]
    model = Station
    page_title = "删除配送站点"
    success_url_name = "stations:stations"
    protected_message = "该配送站点已经有关联司机、车辆或派单任务，不能删除。"
