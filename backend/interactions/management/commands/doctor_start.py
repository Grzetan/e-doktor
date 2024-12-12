import os

from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = "Sets up app"

    def handle(self, *args, **options):
        email = os.getenv("DJANGO_SUPERUSER_EMAIL")
        username = os.getenv("DJANGO_SUPERUSER_USERNAME")
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD")

        if not email or not username or not password:
            self.stdout.write(self.style.ERROR("Environment variables are missing."))
            return

        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.WARNING(f"Superuser '{username}' already exists.")
            )
            return

        try:
            call_command(
                "createsuperuser",
                username=username,
                email=email,
                interactive=False,
            )

            user = User.objects.get(username=username)
            user.set_password(password)
            user.save()

            self.stdout.write(self.style.SUCCESS("Superuser created successfully."))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Superuser creation skipped: {e}"))
