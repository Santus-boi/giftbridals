
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the initial admin account from environment variables."

    def handle(self, *args, **options):
        username = os.getenv("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD", "")
        email = os.getenv("DJANGO_SUPERUSER_EMAIL", "").strip()

        if not username or not password:
            self.stdout.write("Admin bootstrap skipped: credentials not configured.")
            return

        User = get_user_model()
        lookup = {User.USERNAME_FIELD: username}
        user = User.objects.filter(**lookup).first()

        if user:
            changed = False
            if not user.is_staff:
                user.is_staff = True
                changed = True
            if not user.is_superuser:
                user.is_superuser = True
                changed = True
            if changed:
                user.save()
            self.stdout.write(f"Admin '{username}' already exists.")
            return

        kwargs = {User.USERNAME_FIELD: username}
        if email and any(f.name == "email" for f in User._meta.fields):
            kwargs["email"] = email

        User.objects.create_superuser(password=password, **kwargs)
        self.stdout.write(f"Admin '{username}' created successfully.")
