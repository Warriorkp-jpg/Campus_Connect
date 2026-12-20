from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from colleges.models import College


User = get_user_model()


class Command(BaseCommand):
    help = "Create an initial TPO account"

    def handle(self, *args, **options):

        college = College.objects.get(name="JMIT")

        username = input("Enter TPO username: ")
        email = input("Enter TPO email: ")
        password = input("Enter TPO password: ")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role="tpo",
            college=college,
            is_email_verified=True,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"TPO account created: {user.username}"
            )
        )