import hashlib
import secrets

TOKEN_PREFIX = "og_"


def generate_api_token() -> tuple[str, str, str]:
    """Generate a bearer token and return (raw_token, display_prefix, sha256_hash)."""
    raw_token = f"{TOKEN_PREFIX}{secrets.token_urlsafe(32)}"
    display_prefix = raw_token[:12]
    return raw_token, display_prefix, hash_api_token(raw_token)


def hash_api_token(raw_token: str) -> str:
    """Return the hex-encoded SHA-256 digest of a raw API token."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
