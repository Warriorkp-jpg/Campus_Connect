from django.conf import settings
from django.db import models


class PlacementDrive(models.Model):
    company_name = models.CharField(max_length=150)
    job_title = models.CharField(max_length=150)
    description = models.TextField()
    location = models.CharField(max_length=150, blank=True)
    package = models.CharField(max_length=100, blank=True)
    minimum_cgpa = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    maximum_backlogs = models.PositiveSmallIntegerField(default=0)
    deadline = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    college = models.ForeignKey("colleges.College", on_delete=models.CASCADE, related_name="placement_drives")
    recruiter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_drives")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.company_name} - {self.job_title}"
