
import pytest

from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.booking_status import BookingStatus
from app.infrastructure.persistence.repositories.sqlalchemy_booking_repository import (
    SQLAlchemyBookingRepository,
)


def test_add_and_get_booking(db_session, booking):
    """Проверяет сохранение бронирования и получение по ID."""

    repository = SQLAlchemyBookingRepository(db_session)

    repository.add(booking)

    saved_booking = repository.get_by_id(booking.booking_id)

    assert saved_booking is not None
    assert saved_booking.booking_id == booking.booking_id
    assert saved_booking.user_id == booking.user_id
    assert saved_booking.room_id == booking.room_id

    assert saved_booking.stay_period == booking.stay_period
    assert saved_booking.total_price == booking.total_price

    assert len(saved_booking.guests) == 1
    assert saved_booking.guests[0].full_name == "Test Guest"
    assert saved_booking.guests[0].email == "test@example.com"


def test_get_booking_by_id_returns_none(db_session):
    """Проверяет получение несуществующего бронирования."""

    repository = SQLAlchemyBookingRepository(db_session)

    result = repository.get_by_id(BookingId.generate())

    assert result is None


def test_get_bookings_by_user_id(db_session, booking):
    """Проверяет получение всех бронирований пользователя."""

    repository = SQLAlchemyBookingRepository(db_session)

    repository.add(booking)

    result = repository.get_by_user_id(booking.user_id)

    assert len(result) == 1
    assert result[0].booking_id == booking.booking_id
    assert result[0].user_id == booking.user_id


def test_update_booking(db_session, booking):
    """Проверяет обновление состояния бронирования."""

    repository = SQLAlchemyBookingRepository(db_session)

    repository.add(booking)

    booking.start_payment()

    repository.update(booking)

    updated_booking = repository.get_by_id(booking.booking_id)

    assert updated_booking is not None
    assert updated_booking.status == BookingStatus.AWAITING_PAYMENT


def test_update_nonexistent_booking_raises_error(db_session, booking):
    """Проверяет ошибку при обновлении отсутствующего бронирования."""

    repository = SQLAlchemyBookingRepository(db_session)

    with pytest.raises(ValueError, match="Booking not found"):
        repository.update(booking)
