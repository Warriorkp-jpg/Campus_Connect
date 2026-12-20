from rest_framework import generics
from rest_framework.exceptions import PermissionDenied

from .models import Application
from .permissions import ApplicationAccessPermission
from .serializers import ApplicationSerializer, ApplicationStatusSerializer


class ApplicationListCreateView(generics.ListCreateAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [ApplicationAccessPermission]

    def get_queryset(self):
        user = self.request.user
        queryset = Application.objects.select_related(
            "student", "drive", "drive__college", "drive__recruiter"
        )

        if user.role == "student":
            return queryset.filter(student=user)
        if user.role == "recruiter":
            if not user.is_email_verified or not user.is_recruiter_approved:
                raise PermissionDenied("Only approved recruiters can view applicants.")
            return queryset.filter(drive__recruiter=user)
        if user.role == "tpo":
            return queryset.filter(drive__college_id=user.college_id)
        raise PermissionDenied("Your role cannot view applications.")


class ApplicationStatusUpdateView(generics.UpdateAPIView):
    serializer_class = ApplicationStatusSerializer
    permission_classes = [ApplicationAccessPermission]
    http_method_names = ["patch", "options", "head"]

    def get_queryset(self):
        user = self.request.user
        if (
            user.role != "recruiter"
            or not user.is_email_verified
            or not user.is_recruiter_approved
        ):
            raise PermissionDenied("Only approved recruiters can update application status.")
        return Application.objects.filter(drive__recruiter=user)
