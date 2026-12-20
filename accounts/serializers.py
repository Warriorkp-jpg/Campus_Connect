from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.utils import timezone
from rest_framework import serializers

from colleges.models import College
from .models import EmailOTP
from .services import send_email_otp

User = get_user_model()


class StudentRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    def validate_email(self, value):
        email = value.strip().lower()
        domain = email.rsplit("@", 1)[-1]
        college = College.objects.filter(email_domain__iexact=domain, is_active=True).first()
        if not college:
            raise serializers.ValidationError("Please use an active college email address.")
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        self.college = college
        return email

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            role="student",
            college=self.college,
            is_email_verified=False,
        )
        send_email_otp(user)
        return user


class RecruiterRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    college = serializers.PrimaryKeyRelatedField(queryset=College.objects.filter(is_active=True), write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "college"]

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    def create(self, validated_data):
        college = validated_data.pop("college")
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            role="recruiter",
            college=college,
            is_email_verified=False,
            is_recruiter_approved=False,
        )
        send_email_otp(user)
        return user


class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6, min_length=6)

    def validate(self, data):
        user = User.objects.filter(
            email__iexact=data["email"].strip().lower(),
            role__in=["student", "recruiter"],
        ).first()
        if not user:
            raise serializers.ValidationError("Account not found.")
        if user.is_email_verified:
            raise serializers.ValidationError("Email is already verified.")
        otp_record = EmailOTP.objects.filter(user=user, is_used=False).order_by("-created_at").first()
        if not otp_record:
            raise serializers.ValidationError("OTP not found. Please request a new one.")
        if otp_record.expires_at < timezone.now():
            raise serializers.ValidationError("OTP has expired. Please request a new one.")
        if not check_password(data["otp"], otp_record.otp_hash):
            raise serializers.ValidationError("Invalid OTP.")
        data["user"] = user
        data["otp_record"] = otp_record
        return data

    def create(self, validated_data):
        user = validated_data["user"]
        otp_record = validated_data["otp_record"]
        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])
        otp_record.is_used = True
        otp_record.save(update_fields=["is_used"])
        return user


class CurrentUserSerializer(serializers.ModelSerializer):
    college_name = serializers.CharField(source="college.name", read_only=True, allow_null=True)
    resume_uploaded = serializers.BooleanField(source="resume", read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "role", "college", "college_name",
            "is_email_verified", "is_recruiter_approved", "roll_number",
            "branch", "cgpa", "backlogs", "resume_uploaded",
        ]
        read_only_fields = [
            "id", "username", "email", "role", "college", "college_name",
            "is_email_verified", "is_recruiter_approved", "resume_uploaded",
        ]


class StudentProfileSerializer(serializers.ModelSerializer):
    college_name = serializers.CharField(source="college.name", read_only=True)
    resume = serializers.FileField(write_only=True, required=False, allow_null=True)
    resume_uploaded = serializers.BooleanField(source="resume", read_only=True)

    class Meta:
        model = User
        fields = [
            "username", "email", "role", "college", "college_name",
            "roll_number", "branch", "cgpa", "backlogs", "resume", "resume_uploaded",
        ]
        read_only_fields = ["username", "email", "role", "college", "college_name"]

    def validate_resume(self, value):
        if value is None:
            return value
        allowed = (".pdf", ".doc", ".docx")
        if not value.name.lower().endswith(allowed):
            raise serializers.ValidationError("Upload your resume as a PDF, DOC, or DOCX file.")
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("Resume file size must be 5 MB or less.")
        return value

    def validate_cgpa(self, value):
        if value is not None and not 0 <= value <= 10:
            raise serializers.ValidationError("CGPA must be between 0 and 10.")
        return value


class RecruiterReviewSerializer(serializers.ModelSerializer):
    college_name = serializers.CharField(source="college.name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "college_name", "is_email_verified", "is_recruiter_approved"]
        read_only_fields = fields


class CollegePublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = College
        fields = ["id", "name", "email_domain"]


class ResendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        user = User.objects.filter(
            email__iexact=value.strip().lower(),
            role__in=["student", "recruiter"],
        ).first()
        if not user:
            raise serializers.ValidationError("No student or recruiter account was found for this email.")
        if user.is_email_verified:
            raise serializers.ValidationError("This email is already verified.")
        recent_code = EmailOTP.objects.filter(
            user=user,
            created_at__gte=timezone.now() - timedelta(seconds=60),
        ).exists()
        if recent_code:
            raise serializers.ValidationError("Please wait one minute before requesting another code.")
        self.user = user
        return value.strip().lower()

    def create(self, validated_data):
        send_email_otp(self.user)
        return self.user
