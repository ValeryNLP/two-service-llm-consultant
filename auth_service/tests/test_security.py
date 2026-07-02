from app.core.security import hash_password, verify_password, create_access_token, decode_token


def test_hash_and_verify_password():
    password = "test_password_123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong_password", hashed)


def test_create_and_decode_token():
    token = create_access_token(sub="42", role="admin")
    payload = decode_token(token)
    assert payload["sub"] == "42"
    assert payload["role"] == "admin"
    assert "iat" in payload
    assert "exp" in payload
    assert payload["exp"] > payload["iat"]


def test_decode_invalid_token():
    try:
        decode_token("not.a.valid.jwt")
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
