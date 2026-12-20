from django.utils import timezone
from rest_framework import serializers
from .models import PlacementDrive


class PlacementDriveSerializer(serializers.ModelSerializer):
    recruiter_name = serializers.CharField(source="recruiter.username", read_only=True)
    college_name = serializers.CharField(source="college.name", read_only=True)
    applications_count = serializers.IntegerField(source="applications.count", read_only=True)

    class Meta:
        model = PlacementDrive
        fields = [
            "id", "company_name", "job_title", "description", "location",
            "package", "minimum_cgpa", "maximum_backlogs", "deadline",
            "is_active", "created_at", "recruiter_name", "college_name",
            "applications_count",
        ]
        read_only_fields = [
            "id", "created_at", "recruiter_name", "college_name",
            "applications_count",
        ]

    def validate_minimum_cgpa(self, value):
        if not 0 <= value <= 10:
            raise serializers.ValidationError("CGPA must be between 0 and 10.")
        return value

    def validate_deadline(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError("The application deadline must be in the future.")
        return value

    def validate_maximum_backlogs(self, value):
        if value < 0:
            raise serializers.ValidationError("Backlogs cannot be negative.")
        return value
