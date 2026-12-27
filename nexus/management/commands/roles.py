from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    def handle(self, **kwargs):
        for role, actions in {
            "Reader": ["view_record"],
            "Maker": ["view_record", "add_record", "change_record"],
            "Checker": ["view_record", "approve_correction"],
            "Auditor": ["view_record", "view_event"],
        }.items():
            group, created = Group.objects.get_or_create(name="Nexus " + role)
            if created:
                group.permissions.set(Permission.objects.filter(
                    content_type__app_label__in=["registry", "nexus"], codename__in=actions))
