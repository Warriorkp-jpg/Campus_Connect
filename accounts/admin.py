from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User , EmailOTP

class CustomUserAdmin(UserAdmin):
    list_display = (
        'username',
        'email',
        'role',
        'college',
        'is_email_verified',
        'is_active',
    )

    list_filter = (
        'role',
        'college',
        'is_email_verified',
        'is_active',
    )

    search_fields = ('username', 'email')


admin.site.register(User , UserAdmin)


admin.site.register(EmailOTP)