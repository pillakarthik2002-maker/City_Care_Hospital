from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Appointment
from .permissions import IsAppointmentOwnerOrStaff
from .serializers import AppointmentSerializer


class AppointmentViewSet(viewsets.ModelViewSet):
    """
    API endpoint for appointments.
    Patients only see and manage their own appointments; staff see all.
    """

    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated, IsAppointmentOwnerOrStaff]

    def get_queryset(self):
        queryset = Appointment.objects.select_related(
            "patient", "doctor", "doctor__department"
        )
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(patient=self.request.user)

    def perform_create(self, serializer):
        serializer.save(
            patient=self.request.user,
            status=Appointment.Status.PENDING,
        )

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Allow a patient (or staff) to cancel a pending appointment."""
        appointment = self.get_object()
        if appointment.status != Appointment.Status.PENDING:
            return Response(
                {"detail": "Only pending appointments can be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["status", "updated_at"])
        serializer = self.get_serializer(appointment)
        return Response(serializer.data, status=status.HTTP_200_OK)
