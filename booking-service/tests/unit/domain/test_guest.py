
from uuid import UUID

import pytest

from app.domain.entities.guest import Guest


def test_guest_creation():
    guest = Guest(
        full_name="Ivan Ivanov",
        email="ivan@example.com",
        phone="+79990000000",
    )

    assert guest.full_name == "Ivan Ivanov"
    assert guest.email == "ivan@example.com"
    assert guest.phone == "+79990000000"
    assert isinstance(guest.guest_id, UUID)


def test_guest_without_phone():
    guest = Guest(
        full_name="Ivan Ivanov",
        email="ivan@example.com",
    )

    assert guest.phone is None


def test_guest_empty_name():
    with pytest.raises(ValueError, match="full_name cannot be empty"):
        Guest(full_name="   ", email="ivan@example.com")


def test_guest_invalid_email():
    with pytest.raises(ValueError, match="email is invalid"):
        Guest(full_name="Ivan Ivanov", email="invalid-email")


def test_guest_empty_phone_becomes_none():
    guest = Guest(
        full_name="Ivan Ivanov",
        email="ivan@example.com",
        phone="   ",
    )

    assert guest.phone is None
