from django.urls import path
from .views import (
    ApproveRecruiterView,
    CollegeListView,
    CurrentUserView,
    PendingRecruitersView,
    RecruiterRegistrationView,
    ResendOTPView,
    StudentProfileView,
    StudentRegistrationView,
    StudentResumeDownloadView,
    TpoStudentListView,
    VerifyOTPView,
)

urlpatterns = [
    path("colleges/", CollegeListView.as_view(), name="college-list"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("register/student/", StudentRegistrationView.as_view(), name="student-register"),
    path("register/recruiter/", RecruiterRegistrationView.as_view(), name="recruiter-register"),
    path("verify-otp/", VerifyOTPView.as_view(), name="verify-otp"),
    path("resend-otp/", ResendOTPView.as_view(), name="resend-otp"),
    path("student/profile/", StudentProfileView.as_view(), name="student-profile"),
    path("recruiters/pending/", PendingRecruitersView.as_view(), name="pending-recruiters"),
    path("recruiters/<int:pk>/approve/", ApproveRecruiterView.as_view(), name="approve-recruiter"),
    path("students/", TpoStudentListView.as_view(), name="tpo-students"),
    path("students/<int:pk>/resume/", StudentResumeDownloadView.as_view(), name="student-resume"),
]
