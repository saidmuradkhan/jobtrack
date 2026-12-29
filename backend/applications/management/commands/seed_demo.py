import os
import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from applications.demo import APPLICATIONS, EMAILS, fill_demo


class Command(BaseCommand):
    help = "Create a demo user with sample applications and email updates."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo")
        parser.add_argument("--password", help="defaults to DEMO_PASSWORD or a random one")
        parser.add_argument(
            "--reset", action="store_true", help="replace the data of an existing user"
        )

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        username = options["username"]
        password = options["password"] or os.environ.get("DEMO_PASSWORD", "")
        user = User.objects.filter(username=username).first()

        if user and user.applications.exists() and not options["reset"]:
            raise CommandError(f"{username} already has applications, add --reset to replace them")

        printed_password = ""
        if user is None:
            if not password:
                password = printed_password = secrets.token_urlsafe(12)
            user = User.objects.create_user(username=username, password=password)
        elif password:
            user.set_password(password)
            user.save()

        fill_demo(user)

        self.stdout.write(
            f"{username}: {len(APPLICATIONS)} applications and {len(EMAILS)} email updates"
        )
        if printed_password:
            self.stdout.write(f"Password: {printed_password}")
