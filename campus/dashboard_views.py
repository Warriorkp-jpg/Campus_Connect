from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from application.models import Application
from drives.models import PlacementDrive


User = get_user_model()


class TpoDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role != "tpo":
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only TPO users can view this dashboard.")

        college_users = User.objects.filter(college_id=user.college_id)
        college_drives = PlacementDrive.objects.filter(college_id=user.college_id)
        college_applications = Application.objects.filter(
            drive__college_id=user.college_id
        )

        return Response({
            "students": college_users.filter(role="student").count(),
            "recruiters": college_users.filter(role="recruiter").count(),
            "pending_recruiters": college_users.filter(
                role="recruiter",
                is_email_verified=True,
                is_recruiter_approved=False,
            ).count(),
            "total_drives": college_drives.count(),
            "active_drives": college_drives.filter(is_active=True).count(),
            "total_applications": college_applications.count(),
            "shortlisted": college_applications.filter(status=Application.Status.SHORTLISTED).count(),
            "selected": college_applications.filter(status=Application.Status.SELECTED).count(),
        })


class RecruiterDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role != "recruiter":
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only recruiters can view this dashboard.")
        if not user.is_email_verified or not user.is_recruiter_approved:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Your recruiter account is not approved yet.")

        applications = Application.objects.filter(drive__recruiter=user)
        return Response({
            "total_drives": PlacementDrive.objects.filter(recruiter=user).count(),
            "total_applications": applications.count(),
            "applied": applications.filter(status=Application.Status.APPLIED).count(),
            "shortlisted": applications.filter(status=Application.Status.SHORTLISTED).count(),
            "rejected": applications.filter(status=Application.Status.REJECTED).count(),
            "selected": applications.filter(status=Application.Status.SELECTED).count(),
        })
