from django.utils import timezone
from rest_framework import serializers

from .models import Application


class ApplicationSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="drive.company_name", read_only=True)
    job_title = serializers.CharField(source="drive.job_title", read_only=True)
    student_name = serializers.CharField(source="student.username", read_only=True)
    student_id = serializers.IntegerField(source="student.id", read_only=True)
    student_has_resume = serializers.BooleanField(source="student.resume", read_only=True)
    student_email = serializers.EmailField(source="student.email", read_only=True)
    student_roll_number = serializers.CharField(source="student.roll_number", read_only=True)
    student_branch = serializers.CharField(source="student.branch", read_only=True)
    student_cgpa = serializers.DecimalField(source="student.cgpa", max_digits=4, decimal_places=2, read_only=True)
    student_backlogs = serializers.IntegerField(source="student.backlogs", read_only=True)
    student_resume = serializers.FileField(source="student.resume", read_only=True, allow_null=True)
    drive_deadline = serializers.DateTimeField(source="drive.deadline", read_only=True)

    class Meta:
        model = Application
        fields = [
            "id", "drive", "company_name", "job_title", "drive_deadline",
            "student_name", "student_id", "student_has_resume", "student_email", "student_roll_number",
            "student_branch", "student_cgpa", "student_backlogs", "student_resume",
            "status", "applied_at", "updated_at",
        ]
        read_only_fields = [
            "id", "company_name", "job_title", "drive_deadline",
            "student_name", "student_id", "student_has_resume", "student_email", "student_roll_number",
            "student_branch", "student_cgpa", "student_backlogs",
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
        if self.context["request"].user.placement_applications.filter(drive=drive).exists():
            raise serializers.ValidationError("You have already applied to this drive.")
        return drive

    def create(self, validated_data):
        return Application.objects.create(student=self.context["request"].user, **validated_data)


class ApplicationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ["status"]

    def validate_status(self, value):
        application = self.instance
        if application.status in (Application.Status.REJECTED, Application.Status.SELECTED):
            raise serializers.ValidationError("This application is already in a final state.")
        if value not in (Application.Status.SHORTLISTED, Application.Status.REJECTED, Application.Status.SELECTED):
            raise serializers.ValidationError("Choose shortlisted, rejected, or selected.")
        return value
