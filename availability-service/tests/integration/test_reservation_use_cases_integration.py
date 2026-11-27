import pytest
from uuid import uuid4
from datetime import date

from app.application.use_cases.reserve_room import ReserveRoom
from app.application.use_cases.release_room import ReleaseRoom
from app.domain.exceptions.availability_exceptions import (
    RoomNotAvailableError,
)
from app.domain.exceptions.availability_exceptions import (
    ReservationNotFoundError,
)
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.room_id import RoomId

def test_reserve_room_creates_reservation(
    repository,
):
    room_id = uuid4()

    date_range = DateRange(
        start_date=date(2026, 12, 10),
        end_date=date(2026, 12, 15),
    )

    use_case = ReserveRoom(
        repository=repository,
        ttl_minutes=15,
    )

    result = use_case.execute(
        room_id=RoomId(room_id),
        date_range=date_range,
    )

    assert result.reservation_id is not None
    assert result.room_id == room_id
    assert result.start_date == date(2026, 12, 10)
    assert result.end_date == date(2026, 12, 15)
    assert result.status == "RESERVED"
    assert result.expires_at is not None


def test_reserve_room_rejects_overlapping_reservation(
    repository,
):
    room_id = uuid4()

    date_range = DateRange(
        start_date=date(2026, 12, 10),
        end_date=date(2026, 12, 15),
    )

    use_case = ReserveRoom(
        repository=repository,
        ttl_minutes=15,
    )

    use_case.execute(
        room_id=RoomId(room_id),
        date_range=date_range,
    )

    overlapping_range = DateRange(
        start_date=date(2026, 12, 12),
        end_date=date(2026, 12, 18),
    )

    with pytest.raises(RoomNotAvailableError):
        use_case.execute(
            room_id=RoomId(room_id),
            date_range=overlapping_range,
        )


def test_release_reservation(
    repository,
):
    room_id = uuid4()

    date_range = DateRange(
        start_date=date(2026, 12, 20),
        end_date=date(2026, 12, 25),
    )

    reserve = ReserveRoom(
        repository=repository,
    )

    result = reserve.execute(
        room_id=RoomId(room_id),
        date_range=date_range,
    )

    release = ReleaseRoom(
        repository=repository,
    )

    released = release.execute(
        result.reservation_id
    )

    assert released.reservation_id == result.reservation_id
    assert released.status == "RELEASED"


def test_release_missing_reservation_raises_error(
    repository,
):
    release = ReleaseRoom(
        repository=repository,
    )

    with pytest.raises(ReservationNotFoundError):
        release.execute(uuid4())


def test_confirm_reservation(
    repository,
):
    from app.application.use_cases.confirm_reservation import (
        ConfirmReservation,
    )

    room_id = uuid4()

    date_range = DateRange(
        start_date=date(2026, 12, 20),
        end_date=date(2026, 12, 25),
    )

    reserve = ReserveRoom(
        repository=repository,
    )

    reservation = reserve.execute(
        room_id=RoomId(room_id),
        date_range=date_range,
    )

    confirm = ConfirmReservation(
        repository=repository,
    )

    result = confirm.execute(
        reservation.reservation_id
    )

    assert result.reservation_id == reservation.reservation_id
    assert result.status == "CONFIRMED"