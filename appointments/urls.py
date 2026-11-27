from django.urls import path

from . import views

app_name = "appointments"

urlpatterns = [
    path("", views.appointment_list_view, name="list"),
    path("request/", views.appointment_create_view, name="request"),
    path("<int:pk>/cancel/", views.appointment_cancel_view, name="cancel"),
]
