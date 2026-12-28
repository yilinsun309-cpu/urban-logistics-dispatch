from django.urls import path

from . import views

app_name = "dispatch"

urlpatterns = [
    path("", views.DispatchTaskListView.as_view(), name="list"),
    path("new/", views.DispatchTaskCreateView.as_view(), name="create"),
    path("drivers-by-area/", views.get_drivers_by_area, name="drivers_by_area"),
    path("<int:pk>/accept/", views.accept_task, name="accept"),
    path("<int:pk>/complete/", views.complete_task, name="complete"),
    path("<int:pk>/", views.DispatchTaskDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.DispatchTaskUpdateView.as_view(), name="edit"),
]
