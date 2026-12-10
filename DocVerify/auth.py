"""A simple administrator password, stored only as a salted PBKDF2 hash."""
import hashlib
import hmac
import secrets
import time

import database

ITERATIONS = 600_000
MAX_ATTEMPTS = 5
LOCK_SECONDS = 30
_failures = {"count": 0, "locked_until": 0.0}  # shared by all browser sessions


def _derive(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS).hex()


def is_password_set() -> bool:
    return bool(database.get_setting("admin_password"))


def set_password(password: str) -> None:
    if len(password) < 8:
        raise ValueError("Use at least 8 characters.")
    salt = secrets.token_bytes(16)
    database.set_setting("admin_password", f"{salt.hex()}:{_derive(password, salt)}")


def check_password(password: str) -> bool:
    """Return True if correct. Raises ValueError while locked after many failures."""
    wait = _failures["locked_until"] - time.time()
    if wait > 0:
        raise ValueError(f"Too many wrong attempts. Wait {int(wait) + 1} seconds.")
    salt_hex, _, expected = database.get_setting("admin_password").partition(":")
    if expected and hmac.compare_digest(_derive(password, bytes.fromhex(salt_hex)), expected):
        _failures["count"] = 0
        return True
    _failures["count"] += 1
    if _failures["count"] >= MAX_ATTEMPTS:
        _failures.update(count=0, locked_until=time.time() + LOCK_SECONDS)
    return False
