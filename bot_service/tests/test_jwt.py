import time
import pytest
from jose import jwt
from app.core.config import settings
from app.core.jwt import decode_and_validate


def _make_token(sub: str = "1", role: str = "user", exp: int | None = None) -> str:
    payload = {"sub": sub, "role": role, "iat": int(time.time())}
    if exp is not None:
        payload["exp"] = exp
    else:
        payload["exp"] = int(time.time()) + 3600
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)


def test_valid_token():
    token = _make_token(sub="42", role="admin")
    payload = decode_and_validate(token)
    assert payload["sub"] == "42"
    assert payload["role"] == "admin"


def test_invalid_token_raises():
    with pytest.raises(ValueError):
        decode_and_validate("garbage.token.value")


def test_expired_token_raises():
    token = _make_token(sub="1", exp=int(time.time()) - 10)
    with pytest.raises(ValueError, match="expired"):
        decode_and_validate(token)


def test_token_missing_sub():
    payload = {"role": "user", "iat": int(time.time()), "exp": int(time.time()) + 3600}
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)
    with pytest.raises(ValueError, match="subject"):
        decode_and_validate(token)
