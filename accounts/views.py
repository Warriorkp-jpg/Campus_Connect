from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .serializers import StudentProfileSerializer
from rest_framework import status
# Create your views here.

from .serializers import StudentRegistrationSerializer, RecruiterRegistrationSerializer, RecruiterReviewSerializer, VerifyOTPSerializer

class StudentRegistrationView(generics.CreateAPIView):
    serializer_class = StudentRegistrationSerializer
    permission_classes = [AllowAny]



class VerifyOTPView(generics.CreateAPIView):

    serializer_class = VerifyOTPSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        serializer.save()

        return Response(
            {
                "message": "Email verified successfully!",
                "status": "verified"
            },
            status=status.HTTP_200_OK
        )


class StudentProfileView(generics.RetrieveUpdateAPIView):

    serializer_class = StudentProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):

        user = self.request.user

        if user.role != 'student':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied(
                "Only students can access this profile."
            )

        return user



class RecruiterRegistrationView(generics.CreateAPIView):
    serializer_class = RecruiterRegistrationSerializer
    permission_classes = [AllowAny]


class PendingRecruitersView(generics.ListAPIView):
    serializer_class = RecruiterReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role != "tpo":
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only TPO users can review recruiter requests.")
        from django.contrib.auth import get_user_model
        User = get_user_model()
        return User.objects.filter(
            role="recruiter",
            college_id=user.college_id,
            is_email_verified=True,
            is_recruiter_approved=False,
        )


class ApproveRecruiterView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        from django.contrib.auth import get_user_model
        from rest_framework.exceptions import PermissionDenied, NotFound
        User = get_user_model()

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
        return Response(
            {"message": "Recruiter approved successfully.", "recruiter_id": recruiter.id},
            status=status.HTTP_200_OK,
        )
