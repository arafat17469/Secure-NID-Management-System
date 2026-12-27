from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from nexus.models import Token


class Command(BaseCommand):
    help = "Create initial operator groups and enroll the first administrator"

    def handle(self, **kwargs):
        call_command("roles")
        users = get_user_model().objects.filter(is_superuser=True)
        if not users.exists():
            call_command("createsuperuser")
        first = users.order_by("pk").first()
        if first and not Token.objects.filter(user=first).exists():
            call_command("enroll", first.username)
