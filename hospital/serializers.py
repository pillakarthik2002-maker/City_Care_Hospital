from rest_framework import serializers

from .models import Department, Doctor


class DepartmentSerializer(serializers.ModelSerializer):
    """Converts Department model instances to and from JSON."""

    class Meta:
        model = Department
        fields = ("id", "name", "description", "is_active", "created_at")
        read_only_fields = ("id", "created_at")


class DoctorSerializer(serializers.ModelSerializer):
    """Converts Doctor model instances to and from JSON."""

    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Doctor
        fields = (
            "id",
            "name",
            "department",
            "department_name",
            "specialty",
            "phone",
            "email",
            "availability",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "created_at")
