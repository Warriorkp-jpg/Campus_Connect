from django.contrib.auth import get_user_model
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied

from application.models import Application
from drives.models import PlacementDrive

User = get_user_model()


class TpoDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role != "tpo":
            raise PermissionDenied("Only TPO users can view this dashboard.")
        users = User.objects.filter(college_id=user.college_id)
        drives = PlacementDrive.objects.filter(college_id=user.college_id)
        applications = Application.objects.filter(drive__college_id=user.college_id)
        return Response({
            "students": users.filter(role="student").count(),
            "recruiters": users.filter(role="recruiter", is_recruiter_approved=True).count(),
            "pending_recruiters": users.filter(role="recruiter", is_email_verified=True, is_recruiter_approved=False).count(),
            "total_drives": drives.count(),
            "active_drives": drives.filter(is_active=True).count(),
            "total_applications": applications.count(),
            "shortlisted": applications.filter(status=Application.Status.SHORTLISTED).count(),
            "selected": applications.filter(status=Application.Status.SELECTED).count(),
            "rejected": applications.filter(status=Application.Status.REJECTED).count(),
        })


class RecruiterDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role != "recruiter":
            raise PermissionDenied("Only recruiters can view this dashboard.")
        if not user.is_email_verified or not user.is_recruiter_approved:
            raise PermissionDenied("Your recruiter account is not approved yet.")
        applications = Application.objects.filter(drive__recruiter=user)
        return Response({
            "total_drives": PlacementDrive.objects.filter(recruiter=user).count(),
            "active_drives": PlacementDrive.objects.filter(recruiter=user, is_active=True).count(),
            "total_applications": applications.count(),
            "applied": applications.filter(status=Application.Status.APPLIED).count(),
            "shortlisted": applications.filter(status=Application.Status.SHORTLISTED).count(),
            "rejected": applications.filter(status=Application.Status.REJECTED).count(),
            "selected": applications.filter(status=Application.Status.SELECTED).count(),
        })
