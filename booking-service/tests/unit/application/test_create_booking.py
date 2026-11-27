
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from app.application.use_cases.create_booking import CreateBooking
from app.domain.value_objects.booking_status import BookingStatus


@pytest.fixture
def dependencies():
    repository = Mock()
    availability_gateway = Mock()
    db = Mock()

    reservation_id = __import__("uuid").uuid4()
    availability_gateway.reserve_room.return_value = SimpleNamespace(
        reservation_id=reservation_id,
    )

    return repository, availability_gateway, db, reservation_id


def test_create_booking_success(booking_data, dependencies):
    repository, availability, db, reservation_id = dependencies
    outbox = Mock()

    with patch(
        "app.application.use_cases.create_booking.OutboxRepository",
        return_value=outbox,
    ):
        use_case = CreateBooking(repository, availability, db)
        result = use_case.execute(booking_data)

    assert result.status == BookingStatus.AWAITING_PAYMENT
    assert result.availability_reservation_id == reservation_id
    assert result.user_id.value == booking_data.user_id
    assert result.room_id.value == booking_data.room_id
    assert len(result.guests) == 1

    availability.reserve_room.assert_called_once_with(
        room_id=booking_data.room_id,
        start_date=booking_data.check_in,
        end_date=booking_data.check_out,
    )
    repository.add.assert_called_once_with(result)
    outbox.add.assert_called_once()
    db.commit.assert_called_once()
    db.rollback.assert_not_called()
    availability.release_reservation.assert_not_called()


def test_create_booking_outbox_contains_correct_event(
    booking_data,
    dependencies,
):
    repository, availability, db, reservation_id = dependencies
    outbox = Mock()

    with patch(
        "app.application.use_cases.create_booking.OutboxRepository",
        return_value=outbox,
    ):
        result = CreateBooking(repository, availability, db).execute(
            booking_data
        )

    kwargs = outbox.add.call_args.kwargs

    assert kwargs["event_id"] == result.booking_id.value
    assert kwargs["event_type"] == "booking.created"
    assert kwargs["aggregate_type"] == "booking"
    assert kwargs["aggregate_id"] == result.booking_id.value
    assert kwargs["payload"]["booking_id"] == str(
        result.booking_id.value
    )
    assert kwargs["payload"]["user_id"] == str(booking_data.user_id)
    assert kwargs["payload"]["room_id"] == str(booking_data.room_id)


def test_create_booking_repository_error_rolls_back_and_releases(
    booking_data,
    dependencies,
):
    repository, availability, db, reservation_id = dependencies
    repository.add.side_effect = RuntimeError("Database error")

    use_case = CreateBooking(repository, availability, db)

    with pytest.raises(RuntimeError, match="Database error"):
        use_case.execute(booking_data)

    db.rollback.assert_called_once()
    db.commit.assert_not_called()
    availability.release_reservation.assert_called_once_with(
        reservation_id
    )


def test_create_booking_outbox_error_rolls_back_and_releases(
    booking_data,
    dependencies,
):
    repository, availability, db, reservation_id = dependencies
    outbox = Mock()
    outbox.add.side_effect = RuntimeError("Outbox error")

    with patch(
        "app.application.use_cases.create_booking.OutboxRepository",
        return_value=outbox,
    ):
        use_case = CreateBooking(repository, availability, db)

        with pytest.raises(RuntimeError, match="Outbox error"):
            use_case.execute(booking_data)

    repository.add.assert_called_once()
    db.rollback.assert_called_once()
    db.commit.assert_not_called()
    availability.release_reservation.assert_called_once_with(
        reservation_id
    )


def test_create_booking_commit_error_rolls_back_and_releases(
    booking_data,
    dependencies,
):
    repository, availability, db, reservation_id = dependencies
    db.commit.side_effect = RuntimeError("Commit error")
    outbox = Mock()

    with patch(
        "app.application.use_cases.create_booking.OutboxRepository",
        return_value=outbox,
    ):
        use_case = CreateBooking(repository, availability, db)

        with pytest.raises(RuntimeError, match="Commit error"):
            use_case.execute(booking_data)

    db.rollback.assert_called_once()
    availability.release_reservation.assert_called_once_with(
        reservation_id
    )


def test_create_booking_reservation_error_is_propagated(
    booking_data,
    dependencies,
):
    repository, availability, db, _ = dependencies
    availability.reserve_room.side_effect = RuntimeError(
        "Availability service unavailable"
    )

    use_case = CreateBooking(repository, availability, db)

    with pytest.raises(
        RuntimeError,
        match="Availability service unavailable",
    ):
        use_case.execute(booking_data)

    repository.add.assert_not_called()
    db.commit.assert_not_called()
    db.rollback.assert_not_called()
