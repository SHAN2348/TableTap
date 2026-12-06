import base64
import hashlib
import hmac


def compute_signature(timestamp: str, raw_body: bytes, secret: str) -> str:
    """Base64 HMAC-SHA256 of timestamp + raw body, the way Cashfree signs webhooks."""
    signed_data = timestamp.encode("utf-8") + raw_body
    digest = hmac.new(secret.encode("utf-8"), signed_data, hashlib.sha256).digest()
    return base64.b64encode(digest).decode("utf-8")


def verify_signature(timestamp: str, raw_body: bytes, received: str, secret: str) -> bool:
    """Return True only if the received signature matches the one we compute."""
    if not timestamp or not received:
        return False
    expected = compute_signature(timestamp, raw_body, secret)
    # compare_digest takes the same time whether or not the first characters match,
    # so an attacker can't guess the signature one character at a time.
    return hmac.compare_digest(expected, received)


def is_fresh(timestamp: str, now_ms: int, window_ms: int = 5 * 60 * 1000) -> bool:
    """Reject replayed webhooks. Cashfree's timestamp is in milliseconds."""
    try:
        sent_ms = int(timestamp)
    except ValueError:
        return False
    return abs(now_ms - sent_ms) <= window_ms