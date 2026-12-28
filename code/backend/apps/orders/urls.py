from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("", views.DeliveryOrderListView.as_view(), name="list"),
    path("new/", views.DeliveryOrderCreateView.as_view(), name="create"),
    path("estimate/", views.estimate_order_fee, name="estimate"),
    path("items/new/", views.OrderItemCreateView.as_view(), name="item_create"),
    path("<int:pk>/", views.DeliveryOrderDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.DeliveryOrderUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", views.DeliveryOrderDeleteView.as_view(), name="delete"),
]
