from rest_framework import serializers
from .models import PlacementDrive


class PlacementDriveSerializer(serializers.ModelSerializer):
    recruiter_name = serializers.CharField(source="recruiter.username", read_only=True)
    college_name = serializers.CharField(source="college.name", read_only=True)

    class Meta:
        model = PlacementDrive
        fields = [
            "id", "company_name", "job_title", "description", "location",
            "package", "minimum_cgpa", "maximum_backlogs", "deadline",
            "is_active", "created_at", "recruiter_name", "college_name",
        ]
        read_only_fields = [
            "id", "is_active", "created_at", "recruiter_name", "college_name",
        ]

    def validate_minimum_cgpa(self, value):
        if value < 0 or value > 10:
            raise serializers.ValidationError("CGPA must be between 0 and 10.")
        return value
