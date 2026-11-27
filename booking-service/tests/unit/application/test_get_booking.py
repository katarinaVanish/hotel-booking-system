
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.application.use_cases.get_booking import GetBooking
from app.domain.exceptions.booking_exceptions import BookingNotFoundError
from app.domain.value_objects.booking_id import BookingId


def test_get_booking_success(booking):
    repository = Mock()
    repository.get_by_id.return_value = booking

    result = GetBooking(repository).execute(
        booking.booking_id.value
    )

    repository.get_by_id.assert_called_once_with(
        BookingId(booking.booking_id.value)
    )

    assert result.booking_id == booking.booking_id.value
    assert result.user_id == booking.user_id.value
    assert result.room_id == booking.room_id.value


def test_get_booking_not_found():
    repository = Mock()
    repository.get_by_id.return_value = None

    with pytest.raises(
        BookingNotFoundError,
        match="Booking not found",
    ):
        GetBooking(repository).execute(uuid4())

    repository.get_by_id.assert_called_once()
