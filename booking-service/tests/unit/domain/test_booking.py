from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

import pytest

from app.domain.entities.booking import Booking
from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.booking_status import BookingStatus
from app.domain.value_objects.money import Money
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.stay_period import StayPeriod
from app.domain.value_objects.user_id import UserId
from app.domain.exceptions.booking_exceptions import (
    InvalidBookingStateError,
    PaymentRequiredError,
)
from app.domain.entities.cancellation_info import CancellationInfo


@pytest.fixture
def booking():
    today = date.today()

    return Booking(
        user_id=UserId(uuid4()),
        room_id=RoomId(uuid4()),
        stay_period=StayPeriod(
            check_in=today + timedelta(days=10),
            check_out=today + timedelta(days=13),
        ),
        total_price=Money(Decimal("15000.00")),
        guests=[object()],
        availability_reservation_id=uuid4(),
    )


def test_booking_creation(booking):
    assert booking.status == BookingStatus.PENDING
    assert booking.payment_id is None
    assert booking.cancellation_info is None
    assert len(booking.guests) == 1


def test_booking_generates_id(booking):
    assert isinstance(booking.booking_id, BookingId)


def test_booking_requires_at_least_one_guest():
    today = date.today()

    with pytest.raises(
        ValueError,
        match="Booking must contain at least one guest",
    ):
        Booking(
            user_id=UserId(uuid4()),
            room_id=RoomId(uuid4()),
            stay_period=StayPeriod(
                today + timedelta(days=10),
                today + timedelta(days=12),
            ),
            total_price=Money(Decimal("1000")),
            guests=[],
            availability_reservation_id=uuid4(),
        )


def test_booking_rejects_naive_created_at(booking):
    booking.created_at = datetime.now()

    with pytest.raises(
        ValueError,
        match="created_at must be timezone-aware",
    ):
        booking.__post_init__()


def test_booking_rejects_naive_updated_at(booking):
    booking.updated_at = datetime.now()

    with pytest.raises(
        ValueError,
        match="updated_at must be timezone-aware",
    ):
        booking.__post_init__()


def test_start_payment_changes_status(booking):
    booking.start_payment()

    assert booking.status == BookingStatus.AWAITING_PAYMENT


def test_start_payment_rejects_non_pending_booking(booking):
    booking.status = BookingStatus.CONFIRMED

    with pytest.raises(InvalidBookingStateError):
        booking.start_payment()


def test_confirm_booking(booking):
    booking.start_payment()
    payment_id = uuid4()

    booking.confirm(payment_id)

    assert booking.status == BookingStatus.CONFIRMED
    assert booking.payment_id == payment_id


def test_confirm_requires_awaiting_payment(booking):
    with pytest.raises(InvalidBookingStateError):
        booking.confirm(uuid4())


def test_confirm_requires_valid_payment_id(booking):
    booking.start_payment()

    with pytest.raises(PaymentRequiredError):
        booking.confirm("not-a-uuid")


def test_cancel_pending_booking(booking):
    info = CancellationInfo(
        reason="Test cancellation",
        cancelled_at=datetime.now(timezone.utc),
        refund_id=None,
    )

    booking.cancel(info)

    assert booking.status == BookingStatus.CANCELLED
    assert booking.cancellation_info == info


def test_cancel_confirmed_booking_requires_refund(booking):
    booking.start_payment()
    booking.confirm(uuid4())

    info = CancellationInfo(
        reason="Test cancellation",
        cancelled_at=datetime.now(timezone.utc),
        refund_id=None,
    )

    with pytest.raises(PaymentRequiredError):
        booking.cancel(info)


def test_cancel_confirmed_booking_with_refund(booking):
    booking.start_payment()
    booking.confirm(uuid4())

    refund_id = uuid4()

    info = CancellationInfo(
        reason="Test cancellation",
        cancelled_at=datetime.now(timezone.utc),
        refund_id=refund_id,
    )

    booking.cancel(info)

    assert booking.status == BookingStatus.CANCELLED
    assert booking.cancellation_info.refund_id == refund_id


def test_cancel_completed_booking_is_forbidden(booking):
    booking.status = BookingStatus.COMPLETED

    info = CancellationInfo(
        reason="Test",
        cancelled_at=datetime.now(timezone.utc),
        refund_id=None,
    )

    with pytest.raises(InvalidBookingStateError):
        booking.cancel(info)


def test_complete_confirmed_booking(booking):
    booking.start_payment()
    booking.confirm(uuid4())

    booking.complete()

    assert booking.status == BookingStatus.COMPLETED


def test_complete_requires_confirmed_status(booking):
    with pytest.raises(InvalidBookingStateError):
        booking.complete()