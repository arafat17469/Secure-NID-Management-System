"""Create local-only configuration once. Never overwrite existing keys."""
import json
import secrets
from pathlib import Path
from cryptography.fernet import Fernet

path = Path(__file__).with_name(".demo-keys.json")
with path.open("x", encoding="utf8") as file:
    path.chmod(0o600)
    json.dump({"secret": secrets.token_urlsafe(64), "key": Fernet.generate_key().decode()}, file)
