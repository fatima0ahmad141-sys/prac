from security import hash_password, verify_password


def test_hash_is_not_the_password():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert verify_password("secret123", hashed)


def test_wrong_password_is_rejected():
    hashed = hash_password("secret123")
    assert not verify_password("wrong-pass", hashed)
