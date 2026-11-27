from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import PatientProfile


class AccountsTests(TestCase):
    def test_patient_registration_creates_user_and_profile(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "alice_patient",
                "first_name": "Alice",
                "last_name": "Smith",
                "email": "alice@example.com",
                "phone_number": "555-0101",
                "address": "123 Main St",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertRedirects(response, reverse("hospital:home"))
        user = User.objects.get(username="alice_patient")
        self.assertFalse(user.is_staff)
        profile = PatientProfile.objects.get(user=user)
        self.assertEqual(profile.phone_number, "555-0101")

    def test_profile_requires_login(self):
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 302)

    def test_patient_updates_own_profile(self):
        user = User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password="StrongPass123!",
            first_name="Bob",
            last_name="Lee",
        )
        PatientProfile.objects.create(user=user, phone_number="111", address="Old Rd")
        self.client.login(username="bob", password="StrongPass123!")

        response = self.client.post(
            reverse("accounts:profile"),
            {
                "first_name": "Bobby",
                "last_name": "Lee",
                "email": "bob@example.com",
                "phone_number": "222",
                "address": "New Rd",
            },
        )
        self.assertRedirects(response, reverse("accounts:profile"))
        user.refresh_from_db()
        user.patient_profile.refresh_from_db()
        self.assertEqual(user.first_name, "Bobby")
        self.assertEqual(user.patient_profile.phone_number, "222")
