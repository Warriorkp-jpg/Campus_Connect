from django.utils import timezone
from rest_framework import serializers

from drives.models import PlacementDrive
from .models import Application


class ApplicationSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="drive.company_name", read_only=True)
    job_title = serializers.CharField(source="drive.job_title", read_only=True)
    student_name = serializers.CharField(source="student.username", read_only=True)

    class Meta:
        model = Application
        fields = [
            "id", "drive", "company_name", "job_title", "student_name",
            "status", "applied_at", "updated_at",
        ]
        read_only_fields = [
            "id", "company_name", "job_title", "student_name",
            "status", "applied_at", "updated_at",
        ]

    def validate_drive(self, drive):
        user = self.context["request"].user

        if user.role != "student":
            raise serializers.ValidationError("Only students can apply for drives.")
        if not user.is_email_verified:
            raise serializers.ValidationError("Verify your college email before applying.")
        if drive.college_id != user.college_id:
            raise serializers.ValidationError("This drive is not available to your college.")
        if not drive.is_active or drive.deadline < timezone.now():
            raise serializers.ValidationError("This placement drive is closed.")
        if user.cgpa is None or user.cgpa < drive.minimum_cgpa:
            raise serializers.ValidationError("You do not meet the minimum CGPA requirement.")
        if user.backlogs is None or user.backlogs > drive.maximum_backlogs:
            raise serializers.ValidationError("You do not meet the backlog requirement.")
        if Application.objects.filter(student=user, drive=drive).exists():
            raise serializers.ValidationError("You have already applied to this drive.")
        return drive

    def create(self, validated_data):
        return Application.objects.create(
            student=self.context["request"].user,
            **validated_data,
        )


class ApplicationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ["status"]

    def validate_status(self, value):
        application = self.instance
        if application.status in (
            Application.Status.REJECTED,
            Application.Status.SELECTED,
        ):
            raise serializers.ValidationError("This application is already in a final state.")

        if value not in (
            Application.Status.SHORTLISTED,
            Application.Status.REJECTED,
            Application.Status.SELECTED,
        ):
            raise serializers.ValidationError("Choose shortlisted, rejected, or selected.")
        return value
