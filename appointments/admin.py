from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "patient",
        "doctor",
        "appointment_datetime",
        "status",
        "created_at",
    )
    list_filter = ("status", "doctor", "appointment_datetime")
    search_fields = ("patient__username", "doctor__name", "reason")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-appointment_datetime",)
