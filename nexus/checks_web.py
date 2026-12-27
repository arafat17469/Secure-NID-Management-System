from django.contrib.auth.models import User
from django.test import TestCase
from django.conf import settings
from django.utils import timezone
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidSignature
import pyotp
from registry.models import Record, Event
from .models import Token, Correction
from .audit import verify_chain
from .offline import issue, verify


class WebTests(TestCase):
    def setUp(self):
        self.actor = User.objects.create_superuser("maker")
        self.other = User.objects.create_superuser("checker")
        self.enter(self.actor)
        self.data = {"name": "Synthetic", "birth": "2000-01-01",
                     "address": "Example Street", "revision": 0}
        self.assertEqual(self.client.post("/new/", self.data).status_code, 302)
        self.row = Record.objects.get()
        self.url = "/records/" + str(self.row.reference) + "/"

    def enter(self, user):
        self.client.force_login(user)
        session = self.client.session
        session["second_factor"] = user.pk
        session.save()

    def test_separation(self):
        self.client.post(self.url, dict(self.data, name="Revised", revision=1))
        item = Correction.objects.get()
        self.assertEqual(Record.objects.get().read()["name"], "Synthetic")
        post = {"request": item.pk, "decision": "Approved"}
        self.assertEqual(self.client.post("/reviews/", post).status_code, 403)
        self.enter(self.other)
        self.assertContains(self.client.get("/reviews/"), "Revised")
        self.assertEqual(self.client.post("/reviews/", post).status_code, 302)
        self.assertEqual(Record.objects.get().read()["name"], "Revised")
        self.assertEqual(self.client.post("/reviews/", post).status_code, 409)

    def test_audit(self):
        self.client.get(self.url)
        self.assertTrue(verify_chain())
        Event.objects.filter(action="Viewed").update(action="Changed")
        with self.assertRaises(ValueError):
            verify_chain()

    def test_signatures(self):
        key = ec.generate_private_key(ec.SECP256R1())
        token = issue(key, self.row.reference, 1)
        self.assertEqual(verify(key.public_key(), token)["rev"], 1)
        with self.assertRaises(InvalidSignature):
            verify(ec.generate_private_key(ec.SECP256R1()).public_key(), token)
        self.assertContains(self.client.get(f"/card/{self.row.reference}/"), "Offline receipt")

    def test_dashboard(self):
        self.assertContains(self.client.get("/"), "NID Nexus")
        url = "/api/overview/?q=" + str(self.row.reference)[:6]
        self.assertEqual(self.client.get(url).json()["total"], 1)
        for kind, header in [("xlsx", b"PK"), ("pdf", b"%PDF")]:
            content = self.client.get("/report/"+kind+"/").content
            self.assertTrue(content.startswith(header))
            self.assertNotIn(b"Example Street", content)
        self.enter(User.objects.create_user("denied"))
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.get("/report/pdf/").status_code, 403)

    def test_mfa(self):
        self.client.logout()
        self.client.force_login(self.actor)
        self.assertEqual(self.client.get("/api/overview/").url, "/otp/")
        secret = pyotp.random_base32()
        Token.objects.create(user=self.actor, secret=Fernet(settings.DATA_KEY).encrypt(secret.encode()))
        post = {"code": pyotp.TOTP(secret).now()}
        self.assertEqual(self.client.post("/otp/", post).status_code, 302)
        self.assertEqual(self.client.post("/otp/", post).status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 200)
