
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create or configure the initial admin account."

    def handle(self, *args, **options):
        username = os.getenv("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD", "")
        email = os.getenv("DJANGO_SUPERUSER_EMAIL", "").strip()

        if not username or not password:
            self.stdout.write(
                "Admin bootstrap skipped: credentials not configured."
            )
            return

        User = get_user_model()
        lookup = {User.USERNAME_FIELD: username}
        user = User.objects.filter(**lookup).first()

        if user:
            user.is_staff = True
            user.is_superuser = True
            user.set_password(password)
            user.save()

            self.stdout.write(
                f"Admin '{username}' password and permissions updated."
            )
            return

        kwargs = {User.USERNAME_FIELD: username}

        if email and any(
            field.name == "email" for field in User._meta.fields
        ):
            kwargs["email"] = email

        User.objects.create_superuser(password=password, **kwargs)

        self.stdout.write(
            f"Admin '{username}' created successfully."
        )
