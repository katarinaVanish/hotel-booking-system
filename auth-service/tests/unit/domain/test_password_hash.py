import pytest

from app.domain.value_objects.password_hash import PasswordHash


def test_password_hash_accepts_non_empty_value():
    password_hash = PasswordHash("some_hash")

    assert password_hash.value == "some_hash"


def test_password_hash_rejects_empty_value():
    with pytest.raises(ValueError, match="Password hash cannot be empty"):
        PasswordHash("")