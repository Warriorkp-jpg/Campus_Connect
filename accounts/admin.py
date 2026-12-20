from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import EmailOTP, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # Fields shown when editing an existing user.
    fieldsets = UserAdmin.fieldsets + (
        (
            "CampusConnect details",
            {
                "fields": (
                    "role",
                    "college",
                    "is_email_verified",
                    "is_recruiter_approved",
                    "roll_number",
                    "branch",
                    "cgpa",
                    "backlogs",
                    "resume",
                )
            },
        ),
    )

    # Fields shown when creating a user in Django Admin.
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "CampusConnect details",
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "role",
                    "college",
                    "is_email_verified",
                    "is_recruiter_approved",
                ),
            },
        ),
    )

    list_display = (
        "username",
        "email",
        "role",
        "college",
        "is_email_verified",
        "is_active",
    )
    list_filter = (
        "role",
        "college",
        "is_email_verified",
        "is_active",
    )
    search_fields = ("username", "email", "roll_number")


@admin.register(EmailOTP)
class EmailOTPAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at", "expires_at", "is_used")
    list_filter = ("is_used",)
    search_fields = ("user__username", "user__email")
    readonly_fields = ("otp_hash", "created_at")
