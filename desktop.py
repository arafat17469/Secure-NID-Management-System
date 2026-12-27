"""Windows local launcher and encrypted, offline backup console."""
import io
import json
import os
import secrets
import sqlite3
import sys
import tempfile
import webbrowser
import zipfile
from getpass import getpass
from pathlib import Path
from threading import Timer

from cryptography.fernet import Fernet

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "NIDRegistry"
DB = DATA / "demo.sqlite3"
KEYS = DATA / ".demo-keys.json"


def verify(path):
    with sqlite3.connect(path) as conn:
        if conn.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise ValueError("Database integrity check failed")
        conn.execute("SELECT revision FROM registry_record LIMIT 1")
    conn.close()


def backup():
    if not DB.exists() or not KEYS.exists():
        raise ValueError("Start the registry before making a backup.")
    with tempfile.TemporaryDirectory(dir=DATA) as tmp:
        snap = Path(tmp) / "snapshot"
        with sqlite3.connect(DB) as src, sqlite3.connect(snap) as dst:
            src.backup(dst)
        src.close()
        dst.close()
        verify(snap)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(snap, "database")
            z.write(KEYS, "keys")
        key = Fernet.generate_key()
        output = DATA / ("backup-" + secrets.token_hex(6) + ".nid")
        output.write_bytes(Fernet(key).encrypt(buf.getvalue()))
        return output, key


def restore(path, key):
    if DB.exists() or KEYS.exists():
        raise ValueError("Restore requires an empty data directory. Keep the old folder separately.")
    raw = Fernet(key).decrypt(path.read_bytes())
    with tempfile.TemporaryDirectory(dir=DATA) as tmp:
        snap = Path(tmp) / "snapshot"
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            snap.write_bytes(z.read("database"))
            config = json.loads(z.read("keys"))
        verify(snap)
        cipher = Fernet(config["key"])
        with sqlite3.connect(snap) as conn:
            for (payload,) in conn.execute("SELECT payload FROM registry_record"):
                cipher.decrypt(payload)
            conn.execute("DELETE FROM django_session")
        conn.close()
        config["secret"] = secrets.token_urlsafe(64)
        KEYS.write_text(json.dumps(config), encoding="utf8")
        snap.rename(DB)


def start():
    if not KEYS.exists():
        if DB.exists():
            raise ValueError("Missing data key. Restore a matching backup.")
        with KEYS.open("x", encoding="utf8") as file:
            json.dump({"secret": secrets.token_urlsafe(64), "key": Fernet.generate_key().decode()}, file)
    os.environ["NID_STORAGE"] = str(DATA)
    os.environ["DJANGO_SETTINGS_MODULE"] = "portal.settings"
    import django
    django.setup()
    from django.core.management import call_command
    from django.contrib.auth import get_user_model
    from portal.wsgi import application
    from waitress import create_server

    call_command("migrate", interactive=False, verbosity=0)
    call_command("clearsessions")
    from django.contrib.auth.models import Group, Permission
    roles = {
        "Registry readers": ["view_record"],
        "Registry editors": ["view_record", "add_record", "change_record"],
        "Registry auditors": ["view_record", "view_event"],
    }
    for name, codes in roles.items():
        group, created = Group.objects.get_or_create(name=name)
        if created:
            group.permissions.set(Permission.objects.filter(
                content_type__app_label="registry", codename__in=codes))

    if not get_user_model().objects.filter(is_superuser=True).exists():
        print("Create your local administrator account.")
        call_command("createsuperuser")
    server = create_server(application, host="127.0.0.1", port=0)
    url = "http://127.0.0.1:" + str(server.effective_port) + "/"
    print("Open", url, " | Press Ctrl+C to stop.")
    Timer(1, webbrowser.open, args=(url,)).start()
    server.run()


if __name__ == "__main__":
    DATA.mkdir(parents=True, exist_ok=True)
    print("NID REGISTRY   /   FICTIONAL DATA ONLY\nData folder:", DATA)
    choice = input("[Enter] Start   [B] Backup   [R] Restore   [Q] Quit  ").strip().lower()
    if choice == "b":
        path, key = backup()
        print("Backup:", path, "\nSave this recovery key separately:", key.decode())
    elif choice == "r":
        restore(Path(input("Backup path: ").strip('"')), getpass("Recovery key: ").strip())
        print("Restore complete. Restart the application.")
    elif not choice:
        start()
