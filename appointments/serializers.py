from django.utils import timezone
from rest_framework import serializers

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    """Converts Appointment records to and from JSON with validation."""

    patient_username = serializers.CharField(source="patient.username", read_only=True)
    doctor_name = serializers.CharField(source="doctor.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Appointment
        fields = (
            "id",
            "patient",
            "patient_username",
            "doctor",
            "doctor_name",
            "appointment_datetime",
            "reason",
            "status",
            "status_display",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "patient", "created_at", "updated_at")

    def validate_doctor(self, doctor):
        if not doctor.is_active or not doctor.department.is_active:
            raise serializers.ValidationError(
                "This doctor is currently unavailable for appointments."
            )
        return doctor

    def validate_appointment_datetime(self, value):
        request = self.context.get("request")
        is_staff = bool(request and request.user.is_staff)
        if (
            self.instance is not None
            and is_staff
            and value == self.instance.appointment_datetime
        ):
            return value
        if value <= timezone.now():
            raise serializers.ValidationError(
                "Appointment date and time must be in the future."
            )
        return value

    def validate_reason(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError(
                "Please enter a brief reason for the appointment."
            )
        return cleaned

    def validate(self, attrs):
        request = self.context.get("request")
        is_staff = bool(request and request.user.is_staff)

        doctor = attrs.get("doctor", getattr(self.instance, "doctor", None))
        dt = attrs.get(
            "appointment_datetime",
            getattr(self.instance, "appointment_datetime", None),
        )
        new_status = attrs.get("status", getattr(self.instance, "status", None))

        # Only staff can set status to Approved or Completed
        if not is_staff and "status" in attrs:
            if self.instance is None:
                if attrs["status"] != Appointment.Status.PENDING:
                    raise serializers.ValidationError(
                        {"status": "New appointments always start with Pending status."}
                    )
            else:
                if attrs["status"] not in (
                    self.instance.status,
                    Appointment.Status.CANCELLED,
                ):
                    raise serializers.ValidationError(
                        {"status": "Patients can only cancel a pending appointment."}
                    )
                if (
                    attrs["status"] == Appointment.Status.CANCELLED
                    and self.instance.status != Appointment.Status.PENDING
                ):
                    raise serializers.ValidationError(
                        {"status": "Only pending appointments can be cancelled."}
                    )

        # Prevent double-booking active slots for the same doctor
        if doctor and dt and new_status in (
            Appointment.Status.PENDING,
            Appointment.Status.APPROVED,
        ):
            conflict = Appointment.objects.filter(
                doctor=doctor,
                appointment_datetime=dt,
                status__in=[Appointment.Status.PENDING, Appointment.Status.APPROVED],
            )
            if self.instance is not None:
                conflict = conflict.exclude(pk=self.instance.pk)
            if conflict.exists():
                raise serializers.ValidationError(
                    {
                        "appointment_datetime": (
                            "This doctor already has an appointment at that date and time."
                        )
                    }
                )

        return attrs
