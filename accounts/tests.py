from datetime import timedelta

from django.contrib.auth.hashers import make_password
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from colleges.models import College
from .models import EmailOTP, User


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class AccountFlowTests(TestCase):
    def setUp(self):
        self.college = College.objects.create(
            name="Example College",
            email_domain="example.edu",
        )
        self.client = APIClient()

    def test_student_registration_uses_valid_role_and_sends_otp(self):
        response = self.client.post(
            "/api/accounts/register/student/",
            {
                "username": "student1",
                "email": "student1@example.edu",
                "password": "StrongPass123!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="student1")
        self.assertEqual(user.role, "student")
        self.assertFalse(user.is_email_verified)
        self.assertEqual(EmailOTP.objects.filter(user=user).count(), 1)

    def test_recruiter_can_verify_email(self):
        user = User.objects.create_user(
            username="recruiter1",
            email="recruiter@example.com",
            password="StrongPass123!",
            role="recruiter",
            college=self.college,
        )
        EmailOTP.objects.create(
            user=user,
            otp_hash=make_password("123456"),
            expires_at=timezone.now() + timedelta(minutes=5),
        )
        response = self.client.post(
            "/api/accounts/verify-otp/",
            {"email": user.email, "otp": "123456"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.is_email_verified)


    def test_student_can_update_academic_profile(self):
        user = User.objects.create_user(
            username="profile_student",
            email="profile@example.edu",
            password="StrongPass123!",
            role="student",
            college=self.college,
            is_email_verified=True,
        )
        self.client.force_authenticate(user=user)
        response = self.client.patch(
            "/api/accounts/student/profile/",
            {"roll_number": "CC102", "branch": "CSE", "cgpa": 8.25, "backlogs": 0},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertEqual(user.roll_number, "CC102")
        self.assertEqual(str(user.cgpa), "8.25")
        self.assertEqual(user.backlogs, 0)

    def test_resend_otp_invalidates_previous_code(self):
        user = User.objects.create_user(
            username="resend_student",
            email="resend@example.edu",
            password="StrongPass123!",
            role="student",
            college=self.college,
        )
        old_otp = EmailOTP.objects.create(
            user=user,
            otp_hash=make_password("123456"),
            expires_at=timezone.now() + timedelta(minutes=5),
        )
        old_otp.created_at = timezone.now() - timedelta(minutes=2)
        old_otp.save(update_fields=["created_at"])
        response = self.client.post(
            "/api/accounts/resend-otp/",
            {"email": user.email},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        old_otp.refresh_from_db()
        self.assertTrue(old_otp.is_used)
        self.assertEqual(EmailOTP.objects.filter(user=user, is_used=False).count(), 1)


    def test_student_can_upload_pdf_resume(self):
        user = User.objects.create_user(
            username="resume_student",
            email="resume@example.edu",
            password="StrongPass123!",
            role="student",
            college=self.college,
            is_email_verified=True,
        )
        self.client.force_authenticate(user=user)
        resume = SimpleUploadedFile(
            "resume.pdf",
            b"%PDF-1.4 sample resume",
            content_type="application/pdf",
        )
        response = self.client.patch(
            "/api/accounts/student/profile/",
            {"resume": resume},
            format="multipart",
        )
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.resume.name.endswith("resume.pdf"))
        self.assertTrue(response.data["resume_uploaded"])
        download = self.client.get(f"/api/accounts/students/{user.id}/resume/")
        self.assertEqual(download.status_code, 200)
        self.assertIn("attachment", download["Content-Disposition"])
