from rest_framework.permissions import BasePermission, SAFE_METHODS


class CanManagePlacementDrive(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return user.role in ("student", "tpo", "recruiter")
        if request.method == "POST":
            return (
                user.role == "recruiter"
                and user.is_email_verified
                and user.is_recruiter_approved
                and user.college_id is not None
            )
        return user.role in ("recruiter", "tpo")

    def has_object_permission(self, request, view, obj):
        if request.user.role == "tpo":
            return request.user.college_id == obj.college_id
        return request.user.role == "recruiter" and obj.recruiter_id == request.user.id
