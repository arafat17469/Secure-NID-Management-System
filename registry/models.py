import json
import uuid

from cryptography.fernet import Fernet
from django.conf import settings
from django.db import models


class Record(models.Model):
    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    payload = models.BinaryField()
    active = models.BooleanField(default=True, db_index=True)
    revision = models.PositiveIntegerField(default=1)
    updated = models.DateTimeField(auto_now=True)

    def seal(self, fields):
        data = json.dumps([str(self.reference), fields]).encode()
        self.payload = Fernet(settings.DATA_KEY).encrypt(data)

    def read(self):
        ref, fields = json.loads(Fernet(settings.DATA_KEY).decrypt(bytes(self.payload)))
        if ref != str(self.reference):
            raise ValueError("Record mismatch")
        return fields


class Event(models.Model):
    record = models.ForeignKey(Record, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=16)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-timestamp"]
        default_permissions = ("view",)
