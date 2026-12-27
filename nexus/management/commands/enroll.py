import pyotp
from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from nexus.models import Token


class Command(BaseCommand):
    help = "Provision a first authenticator in a private terminal"

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, username, **options):
        user = get_user_model().objects.get(username=username)
        secret = pyotp.random_base32()
        _, created = Token.objects.get_or_create(user=user, defaults={
            "secret": Fernet(settings.DATA_KEY).encrypt(secret.encode())})
        if not created:
            raise CommandError("Already enrolled")
        self.stdout.write("Enter this setup key in the authenticator: " + secret)
