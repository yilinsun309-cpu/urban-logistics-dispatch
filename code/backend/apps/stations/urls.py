from django.urls import path

from . import views

app_name = "stations"

urlpatterns = [
    path("areas/", views.ServiceAreaListView.as_view(), name="areas"),
    path("areas/new/", views.ServiceAreaCreateView.as_view(), name="area_create"),
    path("areas/<int:pk>/", views.ServiceAreaDetailView.as_view(), name="area_detail"),
    path("areas/<int:pk>/edit/", views.ServiceAreaUpdateView.as_view(), name="area_edit"),
    path("areas/<int:pk>/delete/", views.ServiceAreaDeleteView.as_view(), name="area_delete"),
    path("by-area/", views.get_stations_by_area, name="stations_by_area"),
    path("cities/", views.get_cities, name="cities"),
    path("districts/", views.get_districts, name="districts"),
    path("by-city-district/", views.get_stations_by_city_district, name="stations_by_city_district"),
    path("", views.StationListView.as_view(), name="stations"),
    path("new/", views.StationCreateView.as_view(), name="station_create"),
    path("<int:pk>/", views.StationDetailView.as_view(), name="station_detail"),
    path("<int:pk>/edit/", views.StationUpdateView.as_view(), name="station_edit"),
    path("<int:pk>/delete/", views.StationDeleteView.as_view(), name="station_delete"),
]
