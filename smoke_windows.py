"""Run with the packaged interpreter against disposable local storage."""
import os
import tempfile
import threading
import urllib.request
from pathlib import Path
from unittest.mock import patch

import desktop
import waitress
from cryptography.fernet import Fernet, InvalidToken


def test_server():
    real_server = waitress.create_server

    def create_account(command, *args, **kwargs):
        if command == "createsuperuser":
            from django.contrib.auth.models import User
            return User.objects.create_superuser("demo", password=os.urandom(16).hex())
        return original(command, *args, **kwargs)

    def check(app, **kwargs):
        server = real_server(app, **kwargs)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        try:
            url = "http://127.0.0.1:" + str(server.effective_port)
            with urllib.request.urlopen(url, timeout=10) as response:
                assert b"Staff sign in" in response.read()
            assert b"#102f43" in urllib.request.urlopen(url + "/static/registry.css").read()
        finally:
            server.close()
        raise StopIteration

    from django.core.management import call_command as original
    with patch("django.core.management.call_command", create_account), patch("waitress.create_server", check):
        try:
            desktop.start()
        except StopIteration:
            pass
    from registry.models import Record
    row = Record()
    row.seal({"name": "Test"})
    row.save()
    from django.db import connections
    connections.close_all()
    path, key = desktop.backup()
    desktop.DB = desktop.DATA / "restored.sqlite3"
    desktop.KEYS = desktop.DATA / "restored.json"
    try:
        desktop.restore(path, Fernet.generate_key())
        raise AssertionError("Wrong key accepted")
    except InvalidToken:
        pass
    desktop.restore(path, key)
    import sqlite3
    with sqlite3.connect(desktop.DB) as db:
        assert db.execute("SELECT payload FROM registry_record").fetchone()[0] == row.payload
    db.close()
    print("PASS: login page, stylesheet, migrations, backup, wrong key rejection, restore")


with tempfile.TemporaryDirectory() as folder:
    desktop.DATA = Path(folder)
    desktop.DB = desktop.DATA / "demo.sqlite3"
    desktop.KEYS = desktop.DATA / ".demo-keys.json"
    test_server()
