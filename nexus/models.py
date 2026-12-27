from django.db import models
from django.conf import settings


class Token(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    secret = models.BinaryField()
    last_step = models.BigIntegerField(default=-1)
    attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True)
class Correction(models.Model):
    record = models.ForeignKey("registry.Record", on_delete=models.PROTECT)
    maker = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT, related_name="+")
    payload = models.BinaryField()
    version = models.PositiveIntegerField()
    state = models.CharField(max_length=12, default="Pending")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        permissions = [("approve_correction", "Review corrections")]


class Seal(models.Model):
    event = models.OneToOneField("registry.Event", on_delete=models.PROTECT)
    digest = models.CharField(max_length=64)
