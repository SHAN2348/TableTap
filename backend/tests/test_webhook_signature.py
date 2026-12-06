import time

from app.services.webhook_signature import compute_signature, is_fresh, verify_signature

SECRET = "test-secret"
BODY = b'{"event":"PAYMENT_SUCCESS","order_id":"order_123"}'


def test_valid_signature_is_accepted():
    ts = str(int(time.time() * 1000))
    sig = compute_signature(ts, BODY, SECRET)
    assert verify_signature(ts, BODY, sig, SECRET) is True


def test_tampered_body_is_rejected():
    ts = str(int(time.time() * 1000))
    sig = compute_signature(ts, BODY, SECRET)
    tampered = b'{"event":"PAYMENT_SUCCESS","order_id":"order_999"}'
    assert verify_signature(ts, tampered, sig, SECRET) is False


def test_wrong_secret_is_rejected():
    ts = str(int(time.time() * 1000))
    sig = compute_signature(ts, BODY, "another-secret")
    assert verify_signature(ts, BODY, sig, SECRET) is False


def test_missing_signature_is_rejected():
    ts = str(int(time.time() * 1000))
    assert verify_signature(ts, BODY, "", SECRET) is False


def test_fresh_timestamp_is_accepted():
    now = int(time.time() * 1000)
    assert is_fresh(str(now), now) is True


def test_old_timestamp_is_rejected():
    now = int(time.time() * 1000)
    ten_minutes_ago = now - 10 * 60 * 1000
    assert is_fresh(str(ten_minutes_ago), now) is False


def test_garbage_timestamp_is_rejected():
    assert is_fresh("not-a-number", int(time.time() * 1000)) is False