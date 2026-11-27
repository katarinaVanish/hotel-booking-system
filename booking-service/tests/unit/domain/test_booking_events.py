
from datetime import datetime, timezone
from uuid import uuid4

from app.domain.events.booking_events import (
    BookingCreated,
    BookingPaymentStarted,
    BookingConfirmed,
    BookingCancelled,
    BookingCompleted,
    BookingDatesChanged,
    create_event,
)
from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.user_id import UserId
from app.domain.value_objects.room_id import RoomId


def test_create_booking_created_event():
    booking_id = BookingId.generate()
    user_id = UserId(uuid4())
    room_id = RoomId(uuid4())

    event = create_event(
        BookingCreated,
        booking_id=booking_id,
        user_id=user_id,
        room_id=room_id,
    )

    assert isinstance(event, BookingCreated)
    assert event.booking_id == booking_id
    assert event.user_id == user_id
    assert event.room_id == room_id
    assert isinstance(event.event_id, type(uuid4()))
    assert event.occurred_at.tzinfo is not None


def test_create_booking_payment_started_event():
    booking_id = BookingId.generate()

    event = create_event(
        BookingPaymentStarted,
        booking_id=booking_id,
    )

    assert isinstance(event, BookingPaymentStarted)
    assert event.booking_id == booking_id


def test_create_booking_confirmed_event():
    booking_id = BookingId.generate()
    payment_id = uuid4()

    event = create_event(
        BookingConfirmed,
        booking_id=booking_id,
        payment_id=payment_id,
    )

    assert event.booking_id == booking_id
    assert event.payment_id == payment_id


def test_create_booking_cancelled_event():
    booking_id = BookingId.generate()
    refund_id = uuid4()

    event = create_event(
        BookingCancelled,
        booking_id=booking_id,
        reason="Customer request",
        refund_id=refund_id,
    )

    assert event.booking_id == booking_id
    assert event.reason == "Customer request"
    assert event.refund_id == refund_id


def test_create_booking_cancelled_event_without_refund():
    event = create_event(
        BookingCancelled,
        booking_id=BookingId.generate(),
        reason="Customer request",
        refund_id=None,
    )

    assert event.refund_id is None


def test_create_booking_completed_event():
    booking_id = BookingId.generate()

    event = create_event(
        BookingCompleted,
        booking_id=booking_id,
    )

    assert isinstance(event, BookingCompleted)
    assert event.booking_id == booking_id


def test_create_booking_dates_changed_event():
    event = create_event(
        BookingDatesChanged,
        booking_id=BookingId.generate(),
        old_check_in=datetime(2027, 1, 10).date(),
        old_check_out=datetime(2027, 1, 15).date(),
        new_check_in=datetime(2027, 1, 12).date(),
        new_check_out=datetime(2027, 1, 17).date(),
    )

    assert event.old_check_in.isoformat() == "2027-01-10"
    assert event.old_check_out.isoformat() == "2027-01-15"
    assert event.new_check_in.isoformat() == "2027-01-12"
    assert event.new_check_out.isoformat() == "2027-01-17"


def test_create_event_generates_unique_ids():
    event1 = create_event(
        BookingCompleted,
        booking_id=BookingId.generate(),
    )
    event2 = create_event(
        BookingCompleted,
        booking_id=BookingId.generate(),
    )

    assert event1.event_id != event2.event_id
