from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Department, Doctor


def home_view(request):
    """Display the hospital home page with summary counts and featured departments."""
    active_departments = Department.objects.filter(is_active=True)
    active_doctors = Doctor.objects.select_related("department").filter(
        is_active=True,
        department__is_active=True,
    )
    context = {
        "department_count": active_departments.count(),
        "doctor_count": active_doctors.count(),
        "departments": active_departments[:6],
        "doctors": active_doctors[:6],
    }
    return render(request, "hospital/home.html", context)


def department_list_view(request):
    """List all active hospital departments."""
    departments = Department.objects.filter(is_active=True)
    return render(
        request,
        "hospital/department_list.html",
        {"departments": departments},
    )


def department_detail_view(request, pk):
    """Show one department and the active doctors who work in it."""
    department = get_object_or_404(Department, pk=pk, is_active=True)
    doctors = department.doctors.filter(is_active=True)
    return render(
        request,
        "hospital/department_detail.html",
        {
            "department": department,
            "doctors": doctors,
        },
    )


def doctor_list_view(request):
    """List active doctors with optional department and text search filters."""
    doctors = Doctor.objects.select_related("department").filter(
        is_active=True,
        department__is_active=True,
    )
    departments = Department.objects.filter(is_active=True)

    selected_department = request.GET.get("department", "").strip()
    search_query = request.GET.get("q", "").strip()

    if selected_department.isdigit():
        doctors = doctors.filter(department_id=int(selected_department))

    if search_query:
        doctors = doctors.filter(
            Q(name__icontains=search_query)
            | Q(specialty__icontains=search_query)
            | Q(department__name__icontains=search_query)
        )

    return render(
        request,
        "hospital/doctor_list.html",
        {
            "doctors": doctors,
            "departments": departments,
            "selected_department": selected_department,
            "search_query": search_query,
        },
    )


def doctor_detail_view(request, pk):
    """Show full contact and availability details for a single active doctor."""
    doctor = get_object_or_404(
        Doctor.objects.select_related("department"),
        pk=pk,
        is_active=True,
        department__is_active=True,
    )
    return render(
        request,
        "hospital/doctor_detail.html",
        {"doctor": doctor},
    )
