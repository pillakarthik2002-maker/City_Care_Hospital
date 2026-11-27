from django.urls import path

from . import views

app_name = "hospital"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("departments/", views.department_list_view, name="department_list"),
    path(
        "departments/<int:pk>/",
        views.department_detail_view,
        name="department_detail",
    ),
    path("doctors/", views.doctor_list_view, name="doctor_list"),
    path("doctors/<int:pk>/", views.doctor_detail_view, name="doctor_detail"),
]
