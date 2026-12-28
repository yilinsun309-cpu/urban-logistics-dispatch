from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("", views.PaymentListView.as_view(), name="list"),
    path("new/", views.PaymentCreateView.as_view(), name="create"),
    path("<int:pk>/pay/", views.pay_payment, name="pay"),
    path("<int:pk>/", views.PaymentDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.PaymentUpdateView.as_view(), name="edit"),
]
