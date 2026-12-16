import hashlib

from .database import query_all


def hash_password(password):
    return hashlib.sha256(("vending::" + password).encode("utf-8")).hexdigest()


def check_admin(username, password):
    admin = query_all("SELECT * FROM admins WHERE username = ?", (username,))
    if not admin:
        return False
    return admin[0]["password_hash"] == hash_password(password)
