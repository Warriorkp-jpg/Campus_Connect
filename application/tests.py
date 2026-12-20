from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import User
from colleges.models import College
from drives.models import PlacementDrive
from .models import Application


class ApplicationFlowTests(TestCase):
    def setUp(self):
        self.college = College.objects.create(
            name="Example College",
            email_domain="example.edu",
        )
        self.student = User.objects.create_user(
            username="student1",
            email="student1@example.edu",
            password="StrongPass123!",
            role="student",
            college=self.college,
            is_email_verified=True,
            cgpa=8.0,
            backlogs=0,
        )
        self.recruiter = User.objects.create_user(
            username="recruiter1",
            email="recruiter@example.com",
            password="StrongPass123!",
            role="recruiter",
            college=self.college,
            is_email_verified=True,
            is_recruiter_approved=True,
        )
        self.drive = PlacementDrive.objects.create(
            company_name="Example Tech",
            job_title="Python Developer",
            description="Backend developer role",
            minimum_cgpa=7.0,
            maximum_backlogs=0,
            deadline=timezone.now() + timedelta(days=10),
            college=self.college,
            recruiter=self.recruiter,
        )
        self.client = APIClient()

    def test_student_can_apply_once_and_recruiter_can_update_status(self):
        self.client.force_authenticate(user=self.student)
        response = self.client.post(
            "/api/applications/",
            {"drive": self.drive.id},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        application = Application.objects.get(student=self.student, drive=self.drive)
        self.assertEqual(application.status, Application.Status.APPLIED)

        duplicate = self.client.post(
            "/api/applications/",
            {"drive": self.drive.id},
            format="json",
        )
        self.assertEqual(duplicate.status_code, 400)

        self.client.force_authenticate(user=self.recruiter)
        status_response = self.client.patch(
            f"/api/applications/{application.id}/status/",
            {"status": "SHORTLISTED"},
            format="json",
        )
        self.assertEqual(status_response.status_code, 200)
        application.refresh_from_db()
        self.assertEqual(application.status, Application.Status.SHORTLISTED)
