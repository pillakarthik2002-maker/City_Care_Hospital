from django import forms
from django.utils import timezone

from hospital.models import Doctor
from .models import Appointment


class AppointmentRequestForm(forms.ModelForm):
    """Form used by logged-in patients to request a new appointment."""

    class Meta:
        model = Appointment
        fields = ("doctor", "appointment_datetime", "reason")
        widgets = {
            "appointment_datetime": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "reason": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Briefly describe your symptoms or reason for visit...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["doctor"].queryset = Doctor.objects.select_related(
            "department"
        ).filter(is_active=True, department__is_active=True)
        self.fields["doctor"].empty_label = "Choose a doctor..."
        self.fields["appointment_datetime"].input_formats = ["%Y-%m-%dT%H:%M"]

        # Add Bootstrap styling classes
        self.fields["doctor"].widget.attrs["class"] = "form-select"
        self.fields["appointment_datetime"].widget.attrs["class"] = "form-control"
        self.fields["reason"].widget.attrs["class"] = "form-control"

    def clean_appointment_datetime(self):
        dt = self.cleaned_data["appointment_datetime"]
        if dt <= timezone.now():
            raise forms.ValidationError(
                "Please choose a date and time in the future."
            )
        return dt

    def clean_reason(self):
        reason = self.cleaned_data["reason"].strip()
        if not reason:
            raise forms.ValidationError(
                "Please enter a brief reason for your appointment."
            )
        return reason

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get("doctor")
        dt = cleaned_data.get("appointment_datetime")

        if doctor and dt:
            conflict_exists = Appointment.objects.filter(
                doctor=doctor,
                appointment_datetime=dt,
                status__in=[
                    Appointment.Status.PENDING,
                    Appointment.Status.APPROVED,
                ],
            ).exists()
            if conflict_exists:
                self.add_error(
                    "appointment_datetime",
                    "This doctor already has an appointment booked for that time.",
                )

        return cleaned_data
