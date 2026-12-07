import os

from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from accounts.models import UserModel
from accounts.models.mobile import normalize_mobile_number


class Command(BaseCommand):
    help = "Provision an opt-in staff account for local development."

    def handle(self, *args, **options):
        if os.environ.get("DEV_STAFF_ENABLED") != "1":
            return

        mobile = os.environ.get("DEV_STAFF_MOBILE", "")
        name = os.environ.get("DEV_STAFF_NAME", "").strip()
        password = os.environ.get("DEV_STAFF_PASSWORD", "")
        if not mobile or not name or not password:
            raise CommandError("Set DEV_STAFF_MOBILE, DEV_STAFF_NAME and DEV_STAFF_PASSWORD.")
        if len(name) > UserModel._meta.get_field("full_name").max_length:
            raise CommandError("DEV_STAFF_NAME is too long.")
        try:
            mobile = normalize_mobile_number(mobile)
        except ValidationError as error:
            raise CommandError("DEV_STAFF_MOBILE must be a valid Iranian mobile number.") from error

        _, created = UserModel.objects.get_or_create(
            mobile=mobile,
            defaults={
                "full_name": name,
                "password": lambda: make_password(password),
                "is_active": True,
                "is_staff": True,
                "is_superuser": False,
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Development staff account created."))
        else:
            self.stdout.write("Account already exists for DEV_STAFF_MOBILE. Existing account preserved.")
