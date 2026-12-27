import hashlib
import hmac
import json
from django.conf import settings
from django.db import connection, transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from registry.models import Event
from .models import Seal


def digest(event, previous):
    fields = ["nexus-audit-v1", previous, event.pk, event.actor_id,
              event.record_id, event.action, event.timestamp.isoformat()]
    return hmac.new(settings.SECRET_KEY.encode(), json.dumps(fields).encode(), hashlib.sha256).hexdigest()


@receiver(post_save, sender=Event)
@transaction.atomic
def append(sender, instance, created, **kwargs):
    if not created:
        return
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(904031)")
    latest = Seal.objects.order_by("-id").first()
    Seal.objects.create(event=instance, digest=digest(instance, latest.digest if latest else ""))


def verify_chain():
    previous = ""
    if Event.objects.count() != Seal.objects.count():
        raise ValueError("Unsealed events")
    for seal in Seal.objects.select_related("event").order_by("pk").iterator():
        expected = digest(seal.event, previous)
        if not hmac.compare_digest(expected, seal.digest):
            raise ValueError(f"Audit mismatch at {seal.pk}")
        previous = expected
    return previous
