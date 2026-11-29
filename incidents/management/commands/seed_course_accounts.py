import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Create the two course accounts from private environment variables."

    @transaction.atomic
    def handle(self, *args, **options):
        accounts = [
            ("Nazairefabsimple", "SEED_USER_PASSWORD", False),
            ("Nazairefabadmin", "SEED_ADMIN_PASSWORD", True),
        ]
        User = get_user_model()
        for username, variable, is_admin in accounts:
            password = os.environ.get(variable)
            if not password:
                raise CommandError(f"Set {variable} in the private environment.")
            if len(password) < 8 or len(password) > 128:
                raise CommandError(f"{variable} must contain between 8 and 128 characters.")

        for username, variable, is_admin in accounts:
            password = os.environ[variable]
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "is_staff": is_admin,
                    "is_superuser": is_admin,
                    "is_active": True,
                },
            )
            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
            elif is_admin and not user.is_staff:
                user.is_staff = True
                user.is_superuser = True
                user.save(update_fields=["is_staff", "is_superuser"])
            self.stdout.write(
                self.style.SUCCESS(f"{username}: {'créé' if created else 'déjà présent'}")
            )
