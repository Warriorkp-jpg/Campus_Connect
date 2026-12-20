
import secrets

from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.conf import settings

from .models import EmailOTP


def send_email_otp(user):

    # Invalidate previous unused codes before issuing a fresh one.
    EmailOTP.objects.filter(user=user, is_used=False).update(is_used=True)

    # Generate a secure 6-digit OTP
    otp = str(secrets.randbelow(900000) + 100000)

    # Hash OTP before storing it
    otp_hash = make_password(otp)

    # OTP expires after 5 minutes
    expires_at = timezone.now() + timedelta(minutes=5)

    # Save OTP in database
    EmailOTP.objects.create(
        user=user,
        otp_hash=otp_hash,
        expires_at=expires_at
    )

    # Send OTP to student's email
    send_mail(
        subject="CampusConnect Email Verification",
        message=f"""
    Hello {user.username},

    Your CampusConnect verification OTP is: {otp}

    This OTP is valid for 5 minutes.

    If you did not request this, please ignore this email.
    """,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False
    )

