from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from colleges.models import College
from .serializers import (
    CollegePublicSerializer,
    CurrentUserSerializer,
    RecruiterRegistrationSerializer,
    ResendOTPSerializer,
    RecruiterReviewSerializer,
    StudentProfileSerializer,
    StudentRegistrationSerializer,
    VerifyOTPSerializer,
)

User = get_user_model()


class StudentRegistrationView(generics.CreateAPIView):
    serializer_class = StudentRegistrationSerializer
    permission_classes = [AllowAny]


class RecruiterRegistrationView(generics.CreateAPIView):
    serializer_class = RecruiterRegistrationSerializer
    permission_classes = [AllowAny]


class VerifyOTPView(generics.CreateAPIView):
    serializer_class = VerifyOTPSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Email verified successfully!", "status": "verified"})


class CurrentUserView(generics.RetrieveAPIView):
    serializer_class = CurrentUserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class StudentProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        if self.request.user.role != "student":
            raise PermissionDenied("Only students can access this profile.")
        return self.request.user


class CollegeListView(generics.ListAPIView):
    serializer_class = CollegePublicSerializer
    permission_classes = [AllowAny]
    queryset = College.objects.filter(is_active=True).order_by("name")


class PendingRecruitersView(generics.ListAPIView):
    serializer_class = RecruiterReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role != "tpo":
            raise PermissionDenied("Only TPO users can review recruiter requests.")
        return User.objects.filter(
            role="recruiter",
            college_id=user.college_id,
            is_email_verified=True,
            is_recruiter_approved=False,
        ).select_related("college")


class ApproveRecruiterView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        if request.user.role != "tpo":
            raise PermissionDenied("Only TPO users can approve recruiters.")
        recruiter = User.objects.filter(
            pk=pk,
            role="recruiter",
            college_id=request.user.college_id,
            is_email_verified=True,
        ).first()
        if not recruiter:
            raise NotFound("Verified recruiter request not found.")
        recruiter.is_recruiter_approved = True
        recruiter.save(update_fields=["is_recruiter_approved"])
        return Response({"message": "Recruiter approved successfully.", "recruiter_id": recruiter.id})


class TpoStudentListView(generics.ListAPIView):
    serializer_class = CurrentUserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role != "tpo":
            raise PermissionDenied("Only TPO users can view college students.")
        return User.objects.filter(role="student", college_id=user.college_id).order_by("username")



class ResendOTPView(generics.CreateAPIView):
    serializer_class = ResendOTPSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "A new verification code has been sent."})
