from django.apps import AppConfig


class NexusConfig(AppConfig):
    name = "nexus"

    def ready(self):
        from . import audit
