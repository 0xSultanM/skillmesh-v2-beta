from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from recruiter.models import RecruiterProfile


class Command(BaseCommand):
    help = "Create or update an invite-only recruiter account."

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("--email", default="")
        parser.add_argument("--company", required=True)
        parser.add_argument("--password", default="", help="Optional; without it the account cannot sign in until a password is set.")

    def handle(self, *args, **options):
        User = get_user_model()
        username = options["username"].strip()
        company = options["company"].strip()
        if not username or not company:
            raise CommandError("username and --company are required.")

        user, created = User.objects.get_or_create(username=username, defaults={"email": options["email"]})
        if options["email"]:
            user.email = options["email"]
        if options["password"]:
            user.set_password(options["password"])
        elif created:
            user.set_unusable_password()
        user.save()

        profile, _ = RecruiterProfile.objects.update_or_create(
            user=user, defaults={"company": company, "is_active": True}
        )
        self.stdout.write(self.style.SUCCESS(
            f"{'Created' if created else 'Updated'} recruiter {username} ({profile.company})."
        ))
