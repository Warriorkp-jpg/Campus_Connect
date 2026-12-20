from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class CampusConnectTokenSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        if self.user.role in ("student", "recruiter") and not self.user.is_email_verified:
            raise AuthenticationFailed("Please verify your email before logging in.")

        return data
