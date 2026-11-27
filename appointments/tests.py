from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from hospital.models import Department, Doctor
from .models import Appointment


class AppointmentTests(TestCase):
    def setUp(self):
        self.patient_a = User.objects.create_user(
            username="patient_a",
            password="StrongPass123!",
        )
        self.patient_b = User.objects.create_user(
            username="patient_b",
            password="StrongPass123!",
        )
        self.department = Department.objects.create(
            name="Pediatrics",
            description="Child health",
            is_active=True,
        )
        self.doctor = Doctor.objects.create(
            name="Dr. Sam Patel",
            department=self.department,
            specialty="Pediatrician",
            phone="555-3000",
            email="sam@hospital.test",
            availability="Mon-Fri, 10:00 AM - 5:00 PM",
            is_active=True,
        )
        self.future_time = (timezone.now() + timedelta(days=2)).replace(
            second=0, microsecond=0
        )

    def test_past_appointment_rejected_in_form(self):
        self.client.login(username="patient_a", password="StrongPass123!")
        past_time = (timezone.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
        resp = self.client.post(
            reverse("appointments:request"),
            {
                "doctor": self.doctor.pk,
                "appointment_datetime": past_time,
                "reason": "Routine checkup",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 0)

    def test_patient_can_create_and_cancel_own_pending_appointment(self):
        self.client.login(username="patient_a", password="StrongPass123!")
        resp = self.client.post(
            reverse("appointments:request"),
            {
                "doctor": self.doctor.pk,
                "appointment_datetime": self.future_time.strftime("%Y-%m-%dT%H:%M"),
                "reason": "Annual fever check",
            },
        )
        self.assertRedirects(resp, reverse("appointments:list"))
        appt = Appointment.objects.get()
        self.assertEqual(appt.patient, self.patient_a)
        self.assertEqual(appt.status, Appointment.Status.PENDING)

        cancel_resp = self.client.post(
            reverse("appointments:cancel", kwargs={"pk": appt.pk})
        )
        self.assertRedirects(cancel_resp, reverse("appointments:list"))
        appt.refresh_from_db()
        self.assertEqual(appt.status, Appointment.Status.CANCELLED)

    def test_patient_cannot_view_or_cancel_other_patients_appointment_via_api(self):
        appt = Appointment.objects.create(
            patient=self.patient_a,
            doctor=self.doctor,
            appointment_datetime=self.future_time,
            reason="Consultation",
            status=Appointment.Status.PENDING,
        )

        api_client = APIClient()
        # Unauthenticated requests are blocked
        self.assertEqual(api_client.get("/api/appointments/").status_code, 401)

        # Patient B sees 0 appointments and gets 404 when targeting Patient A's appointment
        token_resp = api_client.post(
            "/api/token/",
            {"username": "patient_b", "password": "StrongPass123!"},
            format="json",
        )
        self.assertEqual(token_resp.status_code, 200)
        access_token = token_resp.data["access"]

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        list_resp = api_client.get("/api/appointments/")
        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(len(list_resp.data), 0)

        cancel_resp = api_client.post(f"/api/appointments/{appt.pk}/cancel/")
        self.assertEqual(cancel_resp.status_code, 404)
