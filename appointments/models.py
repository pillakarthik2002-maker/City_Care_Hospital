from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from hospital.models import Doctor


class Appointment(models.Model):
    """An appointment requested by a patient with a doctor."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appointments",
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    appointment_datetime = models.DateTimeField()
    reason = models.CharField(max_length=500)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-appointment_datetime"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_datetime"],
                condition=models.Q(status__in=["pending", "approved"]),
                name="unique_active_doctor_appointment_slot",
            )
        ]

    def clean(self):
        """Validate basic appointment rules on the model."""
        errors = {}

        if not self.reason or not self.reason.strip():
            errors["reason"] = "Please enter a brief reason for the appointment."

        if self._state.adding and self.appointment_datetime:
            if self.appointment_datetime <= timezone.now():
                errors["appointment_datetime"] = (
                    "Appointment date and time must be in the future."
                )

        if self._state.adding and self.doctor_id:
            if not self.doctor.is_active or not self.doctor.department.is_active:
                errors["doctor"] = (
                    "This doctor is currently unavailable for appointments."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return (
            f"{self.patient.username} -> {self.doctor.name} "
            f"({self.appointment_datetime:%Y-%m-%d %H:%M}) [{self.get_status_display()}]"
        )
