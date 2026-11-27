from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from hospital.models import Doctor
from .forms import AppointmentRequestForm
from .models import Appointment


@login_required
def appointment_list_view(request):
    """Display the logged-in patient's own appointment history."""
    appointments = Appointment.objects.select_related(
        "doctor", "doctor__department"
    ).filter(patient=request.user)

    return render(
        request,
        "appointments/appointment_list.html",
        {"appointments": appointments},
    )


@login_required
def appointment_create_view(request):
    """Allow a logged-in patient to request a new appointment."""
    initial = {}
    doctor_id = request.GET.get("doctor", "").strip()
    if doctor_id.isdigit():
        doctor = Doctor.objects.filter(
            pk=int(doctor_id),
            is_active=True,
            department__is_active=True,
        ).first()
        if doctor:
            initial["doctor"] = doctor

    if request.method == "POST":
        form = AppointmentRequestForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user
            appointment.status = Appointment.Status.PENDING
            try:
                appointment.save()
            except IntegrityError:
                form.add_error(
                    "appointment_datetime",
                    "This time slot was just booked. Please pick another time.",
                )
            else:
                messages.success(
                    request,
                    "Your appointment request has been submitted and is currently Pending.",
                )
                return redirect("appointments:list")
        messages.error(request, "Please check the appointment details below.")
    else:
        form = AppointmentRequestForm(initial=initial)

    return render(
        request,
        "appointments/appointment_form.html",
        {"form": form},
    )


@login_required
@require_POST
def appointment_cancel_view(request, pk):
    """Allow a patient to cancel one of their own Pending appointments."""
    appointment = get_object_or_404(Appointment, pk=pk, patient=request.user)

    if appointment.status != Appointment.Status.PENDING:
        messages.error(request, "Only pending appointments can be cancelled.")
        return redirect("appointments:list")

    appointment.status = Appointment.Status.CANCELLED
    appointment.save(update_fields=["status", "updated_at"])
    messages.success(request, "Your appointment has been cancelled.")
    return redirect("appointments:list")
