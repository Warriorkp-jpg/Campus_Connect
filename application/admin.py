from django.contrib import admin
from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("student", "drive", "status", "applied_at")
    list_filter = ("status", "drive__college")
    search_fields = ("student__username", "student__email", "drive__company_name")
    readonly_fields = ("applied_at", "updated_at")
