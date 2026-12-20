from django.db import models
from django.contrib.auth.models import AbstractUser
from colleges.models import College
from django.core.exceptions import ValidationError
from django.conf import settings



class User(AbstractUser):
    
    ROLE = (
        ('student','Student'),
        ('tpo','TPO'),
        ('recruiter','recruiter'),
    )
    
    email = models.EmailField()
    role = models.CharField(max_length=20 , choices=ROLE)
    
    
    college = models.ForeignKey(
       'colleges.College',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='users'
    )
    

    is_email_verified = models.BooleanField(default=False)
    is_recruiter_approved = models.BooleanField(default=False)
    
    roll_number = models.CharField(
        max_length=30,
        blank=True
    )

    branch = models.CharField(
        max_length=100,
        blank=True
    )

    cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True
    )

    backlogs = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    resume = models.FileField(
        upload_to="student_resumes/",
        null=True,
        blank=True,
    )

    def __str__(self):
        return f"{self.username} - {self.role}"
    
    
    def clean(self):
        super().clean()
        if self.role in ['student', 'tpo'] and not self.college:
            raise ValidationError({'college': 'Students and TPOs must be associated with a college.'})
        
        
        


class EmailOTP(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='email_otps'
    )

    otp_hash = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)

    expires_at = models.DateTimeField()

    is_used = models.BooleanField(default=False)

    def __str__(self):
        return f"OTP for {self.user.email}"
