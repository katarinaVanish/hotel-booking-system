
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.application.use_cases.cancel_booking import CancelBooking
from app.domain.exceptions.booking_exceptions import (
    BookingNotFoundError,
    InvalidBookingStateError,
)
from app.domain.value_objects.booking_status import BookingStatus


@pytest.fixture
def cancel_dependencies():
    repository = Mock()
    availability = Mock()
    payment = Mock()
    publisher = Mock()

    refund_id = uuid4()
    payment.refund.return_value = SimpleNamespace(
        refund_id=refund_id,
    )

    return repository, availability, payment, publisher, refund_id


def test_cancel_pending_booking(booking, cancel_dependencies):
    repository, availability, payment, publisher, _ = (
        cancel_dependencies
    )
    repository.get_by_id.return_value = booking

    result = CancelBooking(
        repository,
        availability,
        payment,
        publisher,
    ).execute(booking.booking_id.value, "Customer request")

    assert booking.status == BookingStatus.CANCELLED
    assert booking.cancellation_info.reason == "Customer request"
    assert booking.cancellation_info.refund_id is None

    availability.release_reservation.assert_called_once_with(
        booking.availability_reservation_id
    )
    payment.refund.assert_not_called()
    repository.update.assert_called_once_with(booking)
    publisher.publish.assert_called_once()

    assert result.booking_id == booking.booking_id.value


def test_cancel_awaiting_payment_booking(
    awaiting_payment_booking,
    cancel_dependencies,
):
    repository, availability, payment, publisher, _ = (
        cancel_dependencies
    )
    repository.get_by_id.return_value = awaiting_payment_booking

    result = CancelBooking(
        repository,
        availability,
        payment,
        publisher,
    ).execute(
        awaiting_payment_booking.booking_id.value,
        "Customer request",
    )

    assert result.status == BookingStatus.CANCELLED.value
    payment.refund.assert_not_called()
    availability.release_reservation.assert_called_once()


def test_cancel_confirmed_booking(
    confirmed_booking,
    cancel_dependencies,
):
    repository, availability, payment, publisher, refund_id = (
        cancel_dependencies
    )
    repository.get_by_id.return_value = confirmed_booking

    result = CancelBooking(
        repository,
        availability,
        payment,
        publisher,
    ).execute(
        confirmed_booking.booking_id.value,
        "Customer request",
    )

    assert confirmed_booking.status == BookingStatus.CANCELLED
    assert confirmed_booking.cancellation_info.refund_id == refund_id

    payment.refund.assert_called_once_with(
        confirmed_booking.payment_id
    )
    availability.release_reservation.assert_called_once_with(
        confirmed_booking.availability_reservation_id
    )
    repository.update.assert_called_once_with(confirmed_booking)
    publisher.publish.assert_called_once()

    assert result.status == BookingStatus.CANCELLED.value


def test_cancel_booking_not_found(cancel_dependencies):
    repository, availability, payment, publisher, _ = (
        cancel_dependencies
    )
    repository.get_by_id.return_value = None

    with pytest.raises(BookingNotFoundError):
        CancelBooking(
            repository,
            availability,
            payment,
            publisher,
        ).execute(uuid4(), "Customer request")

    availability.release_reservation.assert_not_called()
    payment.refund.assert_not_called()


def test_cancel_completed_booking_is_rejected(
    booking,
    cancel_dependencies,
):
    repository, availability, payment, publisher, _ = (
        cancel_dependencies
    )
    booking.status = BookingStatus.COMPLETED
    repository.get_by_id.return_value = booking

    with pytest.raises(InvalidBookingStateError):
        CancelBooking(
            repository,
            availability,
            payment,
            publisher,
        ).execute(booking.booking_id.value, "Customer request")

    availability.release_reservation.assert_not_called()
    payment.refund.assert_not_called()


def test_cancel_confirmed_booking_without_payment_id(
    confirmed_booking,
    cancel_dependencies,
):
    repository, availability, payment, publisher, _ = (
        cancel_dependencies
    )
    confirmed_booking.payment_id = None
    repository.get_by_id.return_value = confirmed_booking

    with pytest.raises(InvalidBookingStateError):
        CancelBooking(
            repository,
            availability,
            payment,
            publisher,
        ).execute(
            confirmed_booking.booking_id.value,
            "Customer request",
        )

    payment.refund.assert_not_called()
    availability.release_reservation.assert_not_called()


def test_cancel_booking_without_event_publisher(
    booking,
    cancel_dependencies,
):
    repository, availability, payment, _, _ = (
        cancel_dependencies
    )
    repository.get_by_id.return_value = booking

    result = CancelBooking(
        repository,
        availability,
        payment,
    ).execute(booking.booking_id.value, "Customer request")

    assert result.status == BookingStatus.CANCELLED.value
    repository.update.assert_called_once()


def test_cancel_booking_does_not_update_if_refund_fails(
    confirmed_booking,
    cancel_dependencies,
):
    repository, availability, payment, publisher, _ = (
        cancel_dependencies
    )
    repository.get_by_id.return_value = confirmed_booking
    payment.refund.side_effect = RuntimeError("Refund failed")

    with pytest.raises(RuntimeError, match="Refund failed"):
        CancelBooking(
            repository,
            availability,
            payment,
            publisher,
        ).execute(
            confirmed_booking.booking_id.value,
            "Customer request",
        )

    availability.release_reservation.assert_not_called()
    repository.update.assert_not_called()
    publisher.publish.assert_not_called()


def test_cancel_booking_does_not_update_if_release_fails(
    booking,
    cancel_dependencies,
):
    repository, availability, payment, publisher, _ = (
        cancel_dependencies
    )
    repository.get_by_id.return_value = booking
    availability.release_reservation.side_effect = RuntimeError(
        "Release failed"
    )

    with pytest.raises(RuntimeError, match="Release failed"):
        CancelBooking(
            repository,
            availability,
            payment,
            publisher,
        ).execute(booking.booking_id.value, "Customer request")

    repository.update.assert_not_called()
    publisher.publish.assert_not_called()
