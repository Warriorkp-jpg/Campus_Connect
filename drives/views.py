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
        if user.role not in ("student", "tpo", "recruiter"):
            raise PermissionDenied("Your role cannot access placement drives.")

        queryset = PlacementDrive.objects.filter(
            college_id=user.college_id,
            is_active=True,
            deadline__gte=timezone.now(),
        )
        if user.role == "recruiter":
            queryset = queryset.filter(recruiter=user)
        return queryset.select_related("college", "recruiter")

    def perform_create(self, serializer):
        user = self.request.user
        if not user.college_id:
            raise PermissionDenied("Your account must be linked to a college.")
        serializer.save(recruiter=user, college=user.college)
