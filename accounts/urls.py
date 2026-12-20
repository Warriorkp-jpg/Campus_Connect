from django.urls import path
from .views import (StudentRegistrationView, VerifyOTPView, StudentProfileView, RecruiterRegistrationView, PendingRecruitersView, ApproveRecruiterView)

urlpatterns = [
    path('register/recruiter/', RecruiterRegistrationView.as_view(), name='recruiter-register'),
    path('recruiters/pending/', PendingRecruitersView.as_view(), name='pending-recruiters'),
    path('recruiters/<int:pk>/approve/', ApproveRecruiterView.as_view(), name='approve-recruiter'),
    path(
        'register/student/',
        StudentRegistrationView.as_view(),
        name='student-register'
    ),
    
    
    path(
        'verify-otp/',
        VerifyOTPView.as_view(),
        name='verify-otp'
        
    ),
    
    path(
        'student/profile/',
        StudentProfileView.as_view(),
        name='student-profile'
    ),
]