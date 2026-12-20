from django.utils import timezone
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied

from .models import PlacementDrive
from .permissions import CanManagePlacementDrive
from .serializers import PlacementDriveSerializer


class PlacementDriveListCreateView(generics.ListCreateAPIView):
    serializer_class = PlacementDriveSerializer
    permission_classes = [CanManagePlacementDrive]

    def get_queryset(self):
        user = self.request.user
        queryset = PlacementDrive.objects.select_related("college", "recruiter").prefetch_related("applications")
        if user.role == "student":
            return queryset.filter(
                college_id=user.college_id,
                is_active=True,
                deadline__gte=timezone.now(),
            )
        if user.role == "tpo":
            return queryset.filter(college_id=user.college_id)
        if user.role == "recruiter":
            if not user.is_email_verified or not user.is_recruiter_approved:
                raise PermissionDenied("Your recruiter account is not approved yet.")
            return queryset.filter(recruiter=user)
        raise PermissionDenied("Your role cannot access placement drives.")

    def perform_create(self, serializer):
        user = self.request.user
        if not user.college_id:
            raise PermissionDenied("Your account must be linked to a college.")
        serializer.save(recruiter=user, college=user.college)


class PlacementDriveDetailView(generics.RetrieveUpdateAPIView):
    http_method_names = ["get", "patch", "head", "options"]
    serializer_class = PlacementDriveSerializer
    permission_classes = [CanManagePlacementDrive]

    def get_queryset(self):
        user = self.request.user
        if user.role == "tpo":
            return PlacementDrive.objects.filter(college_id=user.college_id)
        if user.role == "recruiter":
            if not user.is_email_verified or not user.is_recruiter_approved:
                raise PermissionDenied("Your recruiter account is not approved yet.")
            return PlacementDrive.objects.filter(recruiter=user)
        raise PermissionDenied("You cannot manage placement drives.")
