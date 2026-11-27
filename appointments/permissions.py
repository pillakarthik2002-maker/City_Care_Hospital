from rest_framework import permissions


class IsAppointmentOwnerOrStaff(permissions.BasePermission):
    """
    Allow access only to the patient who owns the appointment or a staff user.
    """

    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        return obj.patient == request.user
