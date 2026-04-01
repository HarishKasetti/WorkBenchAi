import hashlib
import hmac
import os
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

SECRET_KEY = b"benchai-super-secret-key-for-hmac-2026"

def generate_rsa_keypair():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key = private_key.public_key()
    
    pem_priv = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    pem_pub = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return pem_priv.decode('utf-8'), pem_pub.decode('utf-8')

def hash_identity(emp_id: str) -> str:
    """Anonymize identity using SHA-256."""
    return hashlib.sha256(emp_id.encode('utf-8')).hexdigest()

def sign_log(log_string: str) -> str:
    """Sign an audit log using HMAC-SHA256 to prevent tampering."""
    h = hmac.new(SECRET_KEY, log_string.encode('utf-8'), hashlib.sha256)
    return h.hexdigest()

def verify_log(log_string: str, signature: str) -> bool:
    """Verify the HMAC signature of an audit log."""
    expected = sign_log(log_string)
    return hmac.compare_digest(expected, signature)
