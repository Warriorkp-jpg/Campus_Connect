import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("accounts", "0004_user_is_recruiter_approved"),
        ("colleges", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="PlacementDrive",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("company_name", models.CharField(max_length=150)),
                ("job_title", models.CharField(max_length=150)),
                ("description", models.TextField()),
                ("location", models.CharField(max_length=150, blank=True)),
                ("package", models.CharField(max_length=100, blank=True)),
                ("minimum_cgpa", models.DecimalField(max_digits=4, decimal_places=2, default=0)),
                ("maximum_backlogs", models.PositiveSmallIntegerField(default=0)),
                ("deadline", models.DateTimeField()),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("college", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="placement_drives", to="colleges.college")),
                ("recruiter", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_drives", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
