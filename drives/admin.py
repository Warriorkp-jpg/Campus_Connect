from django.contrib import admin
from .models import PlacementDrive


@admin.register(PlacementDrive)
class PlacementDriveAdmin(admin.ModelAdmin):
    list_display = ("company_name", "job_title", "college", "recruiter", "deadline", "is_active")
    list_filter = ("is_active", "college")
    search_fields = ("company_name", "job_title", "recruiter__email")
