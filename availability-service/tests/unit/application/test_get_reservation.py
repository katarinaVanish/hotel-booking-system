from datetime import date, datetime, timedelta, timezone
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.application.use_cases.get_reservation import GetReservation
from app.domain.entities.room_availability import RoomAvailability
from app.domain.exceptions.availability_exceptions import (
    ReservationNotFoundError,
)
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.reservation_id import ReservationId
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.availability_status import (
    AvailabilityStatus,
)


def create_reservation():
    now = datetime.now(timezone.utc)

    return RoomAvailability(
        room_id=RoomId(uuid4()),
        date_range=DateRange(
            date(2026, 11, 22),
            date(2026, 11, 25),
        ),
        expires_at=now + timedelta(minutes=15),
    )


def test_get_reservation_success():
    reservation = create_reservation()

    repository = Mock()
    repository.get_by_reservation_id.return_value = reservation

    use_case = GetReservation(repository)

    result = use_case.execute(reservation.reservation_id.value)

    assert result.reservation_id == reservation.reservation_id.value
    assert result.room_id == reservation.room_id.value
    assert result.start_date == reservation.date_range.start_date
    assert result.end_date == reservation.date_range.end_date
    assert result.status == AvailabilityStatus.RESERVED

    repository.get_by_reservation_id.assert_called_once_with(
        reservation.reservation_id
    )


def test_get_reservation_not_found():
    reservation_id = uuid4()

    repository = Mock()
    repository.get_by_reservation_id.return_value = None

    use_case = GetReservation(repository)

    with pytest.raises(
        ReservationNotFoundError,
        match="Reservation not found",
    ):
        use_case.execute(reservation_id)

    repository.get_by_reservation_id.assert_called_once_with(
        ReservationId(reservation_id)
    )