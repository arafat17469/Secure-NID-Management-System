from django.core.management.base import BaseCommand
from nexus.audit import verify_chain


class Command(BaseCommand):
    def handle(self, **kwargs):
        self.stdout.write(verify_chain() or "Empty log")
