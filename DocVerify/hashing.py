"""SHA-256 helpers (Python's built-in hashlib)."""
import hashlib
import hmac


def sha256_bytes(data: bytes) -> str:
    """Return the SHA-256 fingerprint of the data as 64 hexadecimal characters."""
    return hashlib.sha256(data).hexdigest()


def hashes_match(first: str, second: str) -> bool:
    """Compare two hashes in constant time."""
    return hmac.compare_digest(first.lower(), second.lower())


def count_different_characters(first: str, second: str) -> int:
    return sum(a != b for a, b in zip(first, second))
