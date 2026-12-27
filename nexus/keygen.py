from pathlib import Path
from cryptography.hazmat.primitives import serialization as fmt
from cryptography.hazmat.primitives.asymmetric import ec

key = ec.generate_private_key(ec.SECP256R1())
with Path("nexus-private.pem").open("xb") as f:
    f.write(key.private_bytes(fmt.Encoding.PEM, fmt.PrivateFormat.PKCS8, fmt.NoEncryption()))
Path("nexus-public.pem").write_bytes(key.public_key().public_bytes(
    fmt.Encoding.PEM, fmt.PublicFormat.SubjectPublicKeyInfo))
