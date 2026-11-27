from datetime import date, datetime, timedelta, timezone
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.application.use_cases.confirm_reservation import (
    ConfirmReservation,
)
from app.domain.entities.room_availability import RoomAvailability
from app.domain.exceptions.availability_exceptions import (
    ReservationNotFoundError,
    ReservationExpiredError,
    InvalidReservationStateError,
)
from app.domain.value_objects.room_id import RoomId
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
    }

    data.update(kwargs)

    return RoomAvailability(**data)


def test_confirm_reservation_success():
    reservation = create_reservation()

    repository = Mock()
    repository.get_by_reservation_id.return_value = reservation

    use_case = ConfirmReservation(repository)

    result = use_case.execute(reservation.reservation_id.value)

    assert result.status == AvailabilityStatus.CONFIRMED
    assert reservation.status == AvailabilityStatus.CONFIRMED

    repository.update.assert_called_once_with(reservation)


def test_confirm_reservation_not_found():
    reservation_id = uuid4()

    repository = Mock()
    repository.get_by_reservation_id.return_value = None

    use_case = ConfirmReservation(repository)

    with pytest.raises(
        ReservationNotFoundError,
        match="Reservation not found",
    ):
        use_case.execute(reservation_id)

    repository.update.assert_not_called()


def test_confirm_expired_reservation():
    now = datetime.now(timezone.utc)

    reservation = create_reservation(
        created_at=now - timedelta(minutes=20),
        expires_at=now - timedelta(minutes=5),
    )

    repository = Mock()
    repository.get_by_reservation_id.return_value = reservation

    use_case = ConfirmReservation(repository)

    with pytest.raises(ReservationExpiredError):
        use_case.execute(reservation.reservation_id.value)

    repository.update.assert_not_called()


def test_confirm_already_confirmed_reservation():
    reservation = create_reservation(
        status=AvailabilityStatus.CONFIRMED
    )

    repository = Mock()
    repository.get_by_reservation_id.return_value = reservation

    use_case = ConfirmReservation(repository)

    with pytest.raises(InvalidReservationStateError):
        use_case.execute(reservation.reservation_id.value)

    repository.update.assert_not_called()