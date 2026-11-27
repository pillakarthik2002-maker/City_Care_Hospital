from rest_framework import viewsets

from .models import Department, Doctor
from .permissions import IsStaffOrReadOnly
from .serializers import DepartmentSerializer, DoctorSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    """API endpoint for viewing departments (and managing them as staff)."""

    serializer_class = DepartmentSerializer
    permission_classes = [IsStaffOrReadOnly]

    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.is_staff:
            return Department.objects.all()
        return Department.objects.filter(is_active=True)


class DoctorViewSet(viewsets.ModelViewSet):
    """API endpoint for viewing doctors (and managing them as staff)."""

    serializer_class = DoctorSerializer
    permission_classes = [IsStaffOrReadOnly]

    def get_queryset(self):
        queryset = Doctor.objects.select_related("department")
        if not (self.request.user.is_authenticated and self.request.user.is_staff):
            queryset = queryset.filter(is_active=True, department__is_active=True)

        department_id = self.request.query_params.get("department")
        if department_id and department_id.isdigit():
            queryset = queryset.filter(department_id=int(department_id))

        return queryset
