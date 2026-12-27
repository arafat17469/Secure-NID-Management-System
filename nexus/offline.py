"""Offline verification of a training receipt against a trusted public key."""
import base64
import json
import time
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


def issue(key, ref, version):
    data = json.dumps({"type": "NEXUS-DEMO", "ref": str(ref), "rev": version,
                       "expires": int(time.time()) + 300}, separators=(",", ":")).encode()
    signature = key.sign(data, ec.ECDSA(hashes.SHA256()))
    return ".".join(base64.urlsafe_b64encode(part).decode() for part in (data, signature))


def verify(key, token):
    data, signature = (base64.urlsafe_b64decode(v) for v in token.split("."))
    key.verify(signature, data, ec.ECDSA(hashes.SHA256()))
    fields = json.loads(data)
    if fields["type"] != "NEXUS-DEMO" or fields["expires"] <= time.time():
        raise ValueError("Expired or wrong receipt")
    return fields


if __name__ == "__main__":
    import sys
    from pathlib import Path
    public = serialization.load_pem_public_key(Path(sys.argv[1]).read_bytes())
    print(verify(public, input("Scanned token: ").strip()))
