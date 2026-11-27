from datetime import date
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.application.use_cases.reserve_room import ReserveRoom
from app.domain.exceptions.availability_exceptions import (
    RoomNotAvailableError,
)
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.availability_status import (
    AvailabilityStatus,
)


def test_reserve_room_success():
    repository = Mock()

    repository.find_active_overlapping.return_value = []

    use_case = ReserveRoom(
        repository=repository,
        ttl_minutes=15,
    )

    room_id = RoomId(uuid4())

    date_range = DateRange(
        date(2026, 11, 22),
        date(2026, 11, 25),
    )

    result = use_case.execute(
        room_id=room_id,
        date_range=date_range,
    )

    assert result.room_id == room_id.value
    assert result.start_date == date_range.start_date
    assert result.end_date == date_range.end_date
    assert result.status == AvailabilityStatus.RESERVED
    assert result.reservation_id is not None
    assert result.expires_at is not None

    repository.find_active_overlapping.assert_called_once_with(
        room_id=room_id,
        date_range=date_range,
    )

    repository.add.assert_called_once()

    saved_reservation = repository.add.call_args.args[0]

    assert saved_reservation.room_id == room_id
    assert saved_reservation.date_range == date_range


def test_reserve_room_raises_if_room_is_unavailable():
    repository = Mock()

    repository.find_active_overlapping.return_value = [
        Mock()
    ]

    use_case = ReserveRoom(repository)

    room_id = RoomId(uuid4())

    date_range = DateRange(
        date(2026, 11, 22),
        date(2026, 11, 25),
    )

    with pytest.raises(
        RoomNotAvailableError,
        match="Room is not available for the selected dates",
    ):
        use_case.execute(room_id, date_range)

    repository.add.assert_not_called()


@pytest.mark.parametrize("ttl_minutes", [0, -1, -15])
def test_reserve_room_rejects_invalid_ttl(ttl_minutes):
    repository = Mock()

    with pytest.raises(
        ValueError,
        match="ttl_minutes must be positive",
    ):
        ReserveRoom(repository, ttl_minutes=ttl_minutes)


def test_reserve_room_uses_default_ttl():
    repository = Mock()

    use_case = ReserveRoom(repository)

    assert use_case.ttl_minutes == 15