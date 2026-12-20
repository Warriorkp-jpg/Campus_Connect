from rest_framework.permissions import BasePermission, SAFE_METHODS


class ApplicationAccessPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method == "POST":
            return user.role == "student" and user.is_email_verified
        return user.role in ("student", "recruiter", "tpo")
