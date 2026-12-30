from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import get_settings
from app.services.security import (
    WeakPasswordError,
    create_access_token,
    decode_access_token,
    hash_password,
    validate_password_strength,
    verify_password,
)


def test_hash_roundtrip_and_salting():
    h1, h2 = hash_password("Correct-Horse-9battery"), hash_password("Correct-Horse-9battery")
    assert h1 != h2 and h1.startswith("$argon2")
    assert verify_password("Correct-Horse-9battery", h1)
    assert not verify_password("wrong", h1)
    assert not verify_password("x", "not-a-hash")


@pytest.mark.parametrize("pw", ["short1A", "alllowercase12345", "ALLUPPERCASE12345", "NoDigitsHereAtAll"])
def test_weak_passwords_rejected(pw):
    with pytest.raises(WeakPasswordError):
        validate_password_strength(pw)


def test_token_roundtrip():
    payload = decode_access_token(create_access_token(7, "admin"))
    assert payload["sub"] == "7" and payload["role"] == "admin"


def test_expired_token_rejected():
    old = datetime.now(UTC) - timedelta(hours=2)
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(create_access_token(1, "viewer", now=old))


def test_tampered_signature_rejected():
    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(create_access_token(1, "viewer") + "x")


def test_alg_none_rejected():
    now = datetime.now(UTC)
    forged = jwt.encode(
        {"sub": "1", "iat": now, "exp": now + timedelta(minutes=5)}, key=None, algorithm="none"
    )
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(forged)


def test_wrong_key_rejected():
    now = datetime.now(UTC)
    forged = jwt.encode(
        {"sub": "1", "iat": now, "exp": now + timedelta(minutes=5)}, "other-key" * 5, "HS256"
    )
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(forged)


def test_token_without_exp_rejected():
    forged = jwt.encode({"sub": "1", "iat": datetime.now(UTC)}, get_settings().secret_key, "HS256")
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(forged)
