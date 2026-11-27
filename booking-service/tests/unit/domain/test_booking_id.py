from uuid import UUID, uuid4

import pytest

from app.domain.value_objects.booking_id import BookingId


def test_booking_id_creation():
    value = uuid4()

    booking_id = BookingId(value)

    assert booking_id.value == value


def test_booking_id_generates_uuid():
    booking_id = BookingId.generate()

    assert isinstance(booking_id.value, UUID)


def test_booking_ids_are_unique():
    first = BookingId.generate()
    second = BookingId.generate()

    assert first.value != second.value


def test_booking_id_rejects_invalid_value():
    with pytest.raises(ValueError):
        BookingId("invalid")


def test_booking_id_is_immutable():
    booking_id = BookingId(uuid4())

    with pytest.raises(AttributeError):
        booking_id.value = uuid4()