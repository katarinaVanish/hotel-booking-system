from uuid import uuid4
from datetime import date

from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.reservation_id import ReservationId
from app.domain.value_objects.date_range import DateRange


def test_add_and_get_reservation(
    repository,
    reservation,
):
    repository.add(reservation)

    result = repository.get_by_reservation_id(
        reservation.reservation_id
    )

    assert result is not None
    assert result.reservation_id == reservation.reservation_id
    assert result.room_id == reservation.room_id
    assert result.status == reservation.status


def test_get_missing_reservation_returns_none(
    repository,
):
    result = repository.get_by_reservation_id(
        ReservationId.generate()
    )

    assert result is None


def test_find_active_overlapping_finds_reservation(
    repository,
    reservation,
    room_id,
):
    repository.add(reservation)

    from datetime import date

    from app.domain.value_objects.date_range import DateRange

    overlapping_range = DateRange(
        start_date=date(2026, 12, 3),
        end_date=date(2026, 12, 7),
    )

    result = repository.find_active_overlapping(
        room_id=RoomId(room_id),
        date_range=overlapping_range,
    )

    assert len(result) == 1
    assert result[0].reservation_id == reservation.reservation_id


def test_find_active_overlapping_returns_empty_for_different_room(
    repository,
    reservation,
):
    repository.add(reservation)

    from datetime import date

    from app.domain.value_objects.date_range import DateRange

    another_room = RoomId(uuid4())

    search_range = DateRange(
        start_date=date(2026, 12, 3),
        end_date=date(2026, 12, 7),
    )

    result = repository.find_active_overlapping(
        room_id=another_room,
        date_range=search_range,
    )

    assert result == []


def test_update_reservation(
    repository,
    reservation,
):
    repository.add(reservation)

    reservation.confirm()

    repository.update(reservation)

    result = repository.get_by_reservation_id(
        reservation.reservation_id
    )

    assert result is not None
    assert result.status == reservation.status

def test_overlapping_reservation_is_detected(
    repository,
    reservation,
    room_id,
):
    repository.add(reservation)

    from datetime import date

    from app.domain.value_objects.date_range import DateRange

    overlapping_range = DateRange(
        start_date=date(2026, 12, 4),
        end_date=date(2026, 12, 6),
    )

    result = repository.find_active_overlapping(
        room_id=RoomId(room_id),
        date_range=overlapping_range,
    )

    assert result
    assert result[0].room_id == RoomId(room_id)

    def test_adjacent_dates_do_not_overlap(
            repository,
            reservation,
            room_id,
    ):
        repository.add(reservation)

        from datetime import date

        from app.domain.value_objects.date_range import DateRange

        adjacent_range = DateRange(
            start_date=date(2026, 12, 5),
            end_date=date(2026, 12, 10),
        )

        result = repository.find_active_overlapping(
            room_id=RoomId(room_id),
            date_range=adjacent_range,
        )

        assert result == []