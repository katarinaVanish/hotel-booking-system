from datetime import date, datetime, timedelta, timezone
from uuid import uuid4

import pytest

from app.domain.entities.room_availability import RoomAvailability
from app.domain.exceptions.availability_exceptions import (
    ReservationExpiredError,
    InvalidReservationStateError,
)
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.reservation_id import ReservationId
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.availability_status import (
    AvailabilityStatus,
)


def create_reservation(**kwargs):
    now = datetime.now(timezone.utc)

    data = {
        "room_id": RoomId(uuid4()),
        "date_range": DateRange(
            date(2026, 11, 22),
            date(2026, 11, 25),
        ),
        "expires_at": now + timedelta(minutes=15),
        "created_at": now,
        "updated_at": now,
    }

    data.update(kwargs)

    return RoomAvailability(**data)


def test_room_availability_creation():
    reservation = create_reservation()

    assert isinstance(reservation.room_id, RoomId)
    assert isinstance(reservation.date_range, DateRange)
    assert isinstance(reservation.reservation_id, ReservationId)
    assert reservation.status == AvailabilityStatus.RESERVED
    assert reservation.expires_at.tzinfo is not None


def test_room_availability_generates_reservation_id():
    reservation = create_reservation()

    assert isinstance(reservation.reservation_id, ReservationId)
    assert isinstance(reservation.reservation_id.value, type(uuid4()))


def test_room_availability_rejects_naive_expires_at():
    with pytest.raises(
        ValueError,
        match="expires_at must be timezone-aware",
    ):
        create_reservation(
            expires_at=datetime.now()
        )


def test_room_availability_rejects_naive_created_at():
    now = datetime.now(timezone.utc)

    with pytest.raises(
        ValueError,
        match="created_at must be timezone-aware",
    ):
        create_reservation(
            created_at=datetime.now(),
            expires_at=now + timedelta(minutes=15),
        )


def test_room_availability_rejects_naive_updated_at():
    with pytest.raises(
        ValueError,
        match="updated_at must be timezone-aware",
    ):
        create_reservation(
            updated_at=datetime.now()
        )


def test_room_availability_rejects_expiration_before_creation():
    now = datetime.now(timezone.utc)

    with pytest.raises(
        ValueError,
        match="expires_at must be later than created_at",
    ):
        create_reservation(
            created_at=now,
            expires_at=now - timedelta(minutes=1),
        )


def test_occupies_room_when_reserved():
    reservation = create_reservation()

    assert reservation.occupies_room is True


def test_occupies_room_when_confirmed():
    reservation = create_reservation(
        status=AvailabilityStatus.CONFIRMED
    )

    assert reservation.occupies_room is True


def test_does_not_occupy_room_when_released():
    reservation = create_reservation(
        status=AvailabilityStatus.RELEASED
    )

    assert reservation.occupies_room is False


def test_does_not_occupy_room_when_expired():
    reservation = create_reservation(
        status=AvailabilityStatus.EXPIRED
    )

    assert reservation.occupies_room is False


def test_reserved_reservation_is_not_expired():
    now = datetime.now(timezone.utc)

    reservation = create_reservation(
        created_at=now,
        expires_at=now + timedelta(minutes=15),
    )

    assert reservation.is_expired(now) is False


def test_reserved_reservation_is_expired():
    now = datetime.now(timezone.utc)

    reservation = create_reservation(
        created_at=now - timedelta(minutes=20),
        expires_at=now - timedelta(minutes=5),
    )

    assert reservation.is_expired(now) is True


def test_confirmed_reservation_is_not_expired():
    now = datetime.now(timezone.utc)

    reservation = create_reservation(
        created_at=now - timedelta(minutes=20),
        expires_at=now - timedelta(minutes=5),
        status=AvailabilityStatus.CONFIRMED,
    )

    assert reservation.is_expired(now) is False


def test_confirm_reservation():
    now = datetime.now(timezone.utc)
    reservation = create_reservation(
        created_at=now - timedelta(minutes=1),
        expires_at=now + timedelta(minutes=15),
    )

    reservation.confirm(now)

    assert reservation.status == AvailabilityStatus.CONFIRMED
    assert reservation.updated_at == now


def test_confirm_already_confirmed_reservation():
    reservation = create_reservation(
        status=AvailabilityStatus.CONFIRMED
    )

    with pytest.raises(
        InvalidReservationStateError,
        match="Reservation is already confirmed",
    ):
        reservation.confirm()


def test_confirm_released_reservation():
    reservation = create_reservation(
        status=AvailabilityStatus.RELEASED
    )

    with pytest.raises(
        InvalidReservationStateError,
        match="Only RESERVED reservations can be confirmed",
    ):
        reservation.confirm()


def test_confirm_expired_reservation():
    now = datetime.now(timezone.utc)

    reservation = create_reservation(
        created_at=now - timedelta(minutes=20),
        expires_at=now - timedelta(minutes=5),
    )

    with pytest.raises(
        ReservationExpiredError,
        match="Reservation has expired",
    ):
        reservation.confirm(now)


def test_release_reservation():
    now = datetime.now(timezone.utc)
    reservation = create_reservation(
        created_at=now - timedelta(minutes=1),
        expires_at=now + timedelta(minutes=15),
    )

    reservation.release(now)

    assert reservation.status == AvailabilityStatus.RELEASED
    assert reservation.updated_at == now


def test_release_already_released_reservation():
    reservation = create_reservation(
        status=AvailabilityStatus.RELEASED
    )

    with pytest.raises(
        InvalidReservationStateError,
        match="Reservation is not active",
    ):
        reservation.release()


def test_expire_reservation():
    now = datetime.now(timezone.utc)

    reservation = create_reservation(
        created_at=now - timedelta(minutes=20),
        expires_at=now - timedelta(minutes=5),
    )

    reservation.expire(now)

    assert reservation.status == AvailabilityStatus.EXPIRED
    assert reservation.updated_at == now


def test_expire_before_expiration_time():
    now = datetime.now(timezone.utc)

    reservation = create_reservation(
        created_at=now,
        expires_at=now + timedelta(minutes=15),
    )

    with pytest.raises(
        InvalidReservationStateError,
        match="Reservation expiration time has not been reached",
    ):
        reservation.expire(now)


def test_expire_confirmed_reservation():
    reservation = create_reservation(
        status=AvailabilityStatus.CONFIRMED
    )

    with pytest.raises(
        InvalidReservationStateError,
        match="Only RESERVED reservations can expire",
    ):
        reservation.expire()