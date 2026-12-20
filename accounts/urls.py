from django.urls import path
from .views import StudentRegistrationView,VerifyOTPView,StudentProfileView

urlpatterns = [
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