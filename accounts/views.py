from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .serializers import StudentProfileSerializer
from rest_framework import status
# Create your views here.

from .serializers import StudentRegistrationSerializer,VerifyOTPSerializer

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


class StudentProfileView(generics.RetrieveAPIView):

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
