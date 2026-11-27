
from datetime import date, timedelta
from unittest.mock import Mock, patch
from uuid import uuid4

import pytest

from app.application.use_cases.complete_booking import CompleteBooking
from app.domain.exceptions.booking_exceptions import (
    BookingNotFoundError,
    InvalidBookingStateError,
)
from app.domain.value_objects.booking_status import BookingStatus


def test_complete_booking_success(confirmed_booking):
    repository = Mock()
    publisher = Mock()
    repository.get_by_id.return_value = confirmed_booking

    checkout_date = confirmed_booking.stay_period.check_out

    class FakeDate:
        @staticmethod
        def today():
            return checkout_date

    with patch(
        "app.application.use_cases.complete_booking.date",
        FakeDate,
    ):
        result = CompleteBooking(
            repository,
            publisher,
        ).execute(confirmed_booking.booking_id.value)

    assert confirmed_booking.status == BookingStatus.COMPLETED
    repository.update.assert_called_once_with(confirmed_booking)
    publisher.publish.assert_called_once()
    assert result.booking_id == confirmed_booking.booking_id.value


def test_complete_booking_without_event_publisher(confirmed_booking):
    repository = Mock()
    repository.get_by_id.return_value = confirmed_booking

    checkout_date = confirmed_booking.stay_period.check_out

    class FakeDate:
        @staticmethod
        def today():
            return checkout_date

    with patch(
        "app.application.use_cases.complete_booking.date",
        FakeDate,
    ):
        result = CompleteBooking(repository).execute(
            confirmed_booking.booking_id.value
        )

    assert result.booking_id == confirmed_booking.booking_id.value
    assert confirmed_booking.status == BookingStatus.COMPLETED


def test_complete_booking_not_found():
    repository = Mock()
    repository.get_by_id.return_value = None

    with pytest.raises(BookingNotFoundError):
        CompleteBooking(repository).execute(uuid4())

    repository.update.assert_not_called()


def test_complete_booking_before_checkout_is_rejected(
    confirmed_booking,
):
    repository = Mock()
    repository.get_by_id.return_value = confirmed_booking

    with pytest.raises(
        InvalidBookingStateError,
        match="stay period has not finished",
    ):
        CompleteBooking(repository).execute(
            confirmed_booking.booking_id.value
        )

    repository.update.assert_not_called()


def test_complete_booking_invalid_status(booking):
    repository = Mock()
    repository.get_by_id.return_value = booking

    checkout_date = booking.stay_period.check_out

    class FakeDate:
        @staticmethod
        def today():
            return checkout_date

    with patch(
        "app.application.use_cases.complete_booking.date",
        FakeDate,
    ):
        with pytest.raises(InvalidBookingStateError):
            CompleteBooking(repository).execute(
                booking.booking_id.value
            )

    repository.update.assert_not_called()
