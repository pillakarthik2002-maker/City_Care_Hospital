from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Department, Doctor


class HospitalPagesAndApiTests(TestCase):
    def setUp(self):
        self.active_dept = Department.objects.create(
            name="Cardiology",
            description="Heart care",
            is_active=True,
        )
        self.inactive_dept = Department.objects.create(
            name="Archived Dept",
            description="Closed",
            is_active=False,
        )
        self.active_doctor = Doctor.objects.create(
            name="Dr. Maya Rao",
            department=self.active_dept,
            specialty="Cardiologist",
            phone="555-1000",
            email="maya@hospital.test",
            availability="Mon-Fri, 9:00 AM - 3:00 PM",
            is_active=True,
        )
        self.inactive_doctor = Doctor.objects.create(
            name="Dr. Retired",
            department=self.active_dept,
            specialty="Cardiologist",
            phone="555-2000",
            email="retired@hospital.test",
            availability="None",
            is_active=False,
        )

    def test_department_and_doctor_pages_show_only_active_records(self):
        dept_resp = self.client.get(reverse("hospital:department_list"))
        self.assertEqual(dept_resp.status_code, 200)
        self.assertContains(dept_resp, "Cardiology")
        self.assertNotContains(dept_resp, "Archived Dept")

        doc_resp = self.client.get(reverse("hospital:doctor_list"))
        self.assertEqual(doc_resp.status_code, 200)
        self.assertContains(doc_resp, "Dr. Maya Rao")
        self.assertNotContains(doc_resp, "Dr. Retired")

    def test_api_blocks_non_staff_from_creating_department(self):
        api_client = APIClient()
        patient = User.objects.create_user(
            username="patient1",
            password="StrongPass123!",
        )
        api_client.force_authenticate(user=patient)

        resp = api_client.post(
            "/api/departments/",
            {"name": "Neurology", "description": "Brain care"},
            format="json",
        )
        self.assertEqual(resp.status_code, 403)
