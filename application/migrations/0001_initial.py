import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("accounts", "0004_user_is_recruiter_approved"),
        ("drives", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Application",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("APPLIED", "Applied"), ("SHORTLISTED", "Shortlisted"), ("REJECTED", "Rejected"), ("SELECTED", "Selected")], default="APPLIED", max_length=20)),
                ("applied_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("drive", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="applications", to="drives.placementdrive")),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="placement_applications", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-applied_at"]},
        ),
        migrations.AddConstraint(
            model_name="application",
            constraint=models.UniqueConstraint(fields=("student", "drive"), name="unique_student_drive_application"),
        ),
    ]
