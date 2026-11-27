from uuid import uuid4

import pytest

from app.domain.value_objects.reservation_id import ReservationId


def test_reservation_id_creation():
    reservation_uuid = uuid4()

    reservation_id = ReservationId(reservation_uuid)

    assert reservation_id.value == reservation_uuid


def test_reservation_id_generates_uuid():
    reservation_id = ReservationId.generate()

    assert isinstance(reservation_id.value, type(uuid4()))


def test_reservation_id_generates_unique_values():
    first = ReservationId.generate()
    second = ReservationId.generate()

    assert first.value != second.value


def test_reservation_id_rejects_invalid_value():
    with pytest.raises(
        ValueError,
        match="ReservationId must contain a valid UUID",
    ):
        ReservationId("invalid")


def test_reservation_id_is_immutable():
    reservation_id = ReservationId.generate()

    with pytest.raises(AttributeError):
        reservation_id.value = uuid4()