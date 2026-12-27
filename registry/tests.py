from django.contrib.auth.models import User, Permission
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from cryptography.fernet import Fernet

from .models import Record, Event


class RegistryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("operator")
        self.user.user_permissions.set(Permission.objects.filter(content_type__app_label="registry"))
        self.client.force_login(self.user)
        self.data = {"name": "Demo Person", "address": "Example Street",
                     "birth": "2000-02-29", "revision": 0}

    def create(self):
        response = self.client.post("/new/", self.data)
        self.assertEqual(response.status_code, 302)
        self.row = Record.objects.get()
        self.url = response.url
        self.status = reverse("toggle", args=[self.row.reference])

    def test_lifecycle(self):
        self.create()
        self.assertNotIn(b"Demo Person", bytes(self.row.payload))
        self.assertContains(self.client.get(self.url), "Demo Person")
        self.assertNotContains(self.client.get("/"), "Demo Person")
        self.assertContains(self.client.get("/", {"q": self.row.reference}), str(self.row.reference))
        self.assertNotContains(self.client.get("/", {"q": "invalid"}), str(self.row.reference))
        update = dict(self.data, name="Changed", revision=1)
        self.assertEqual(self.client.post(self.url, update).status_code, 302)
        self.assertEqual(self.client.post(self.url, update).status_code, 409)
        self.assertEqual(self.client.post(self.status, {"revision": 2}).status_code, 302)
        self.assertEqual(self.client.post(self.url, update).status_code, 409)
        self.assertEqual(self.client.post(self.status, {"revision": 2}).status_code, 409)
        self.assertEqual(self.client.post(self.status, {"revision": 3}).status_code, 302)
        self.assertEqual(Record.objects.get().read()["name"], "Changed")
        self.assertEqual(list(Event.objects.order_by("pk").values_list("action", flat=True)),
                         ["Created", "Viewed", "Updated", "Archived", "Restored"])

    def test_invalid_dates(self):
        for birth in ["2025-02-29", "1899-12-01", "2999-01-01"]:
            self.client.post("/new/", dict(self.data, birth=birth))
        self.assertFalse(Record.objects.exists())

    def test_permissions(self):
        self.create()
        viewer = User.objects.create_user("viewer")
        self.client.force_login(viewer)
        self.assertEqual(self.client.get("/").status_code, 403)
        viewer.user_permissions.add(Permission.objects.get(codename="view_record"))
        self.assertContains(self.client.get(self.url), "Demo Person")
        self.assertNotContains(self.client.get(self.url), "Recent activity")
        for url in (self.url, self.status, "/new/"):
            self.assertEqual(self.client.post(url, self.data).status_code, 403)

    def test_session_and_csrf(self):
        self.create()
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.get("/").status_code, 302)
        client.force_login(self.user)
        self.assertEqual(client.post(self.status, {"revision": 1}).status_code, 403)
        self.assertEqual(client.get(self.status).status_code, 405)
        self.assertIn("no-store", client.get(self.url)["Cache-Control"])

    def test_invalid_key(self):
        self.create()
        with override_settings(DATA_KEY=Fernet.generate_key()):
            self.assertEqual(self.client.get(self.url).status_code, 503)

    def test_lockout(self):
        client = Client()
        for _ in range(6):
            response = client.post("/login/", {"username": "operator", "password": "invalid"})
        self.assertEqual(response.status_code, 429)

    def test_paging(self):
        for _ in range(13):
            self.client.post("/new/", self.data)
        self.assertContains(self.client.get("/"), "Next")
        self.assertContains(self.client.get("/?page=2"), "Previous")
