from app.domain.value_objects.booking_status import BookingStatus


def test_booking_status_values():
    assert BookingStatus.PENDING.value == "PENDING"
    assert BookingStatus.AWAITING_PAYMENT.value == "AWAITING_PAYMENT"
    assert BookingStatus.CONFIRMED.value == "CONFIRMED"
    assert BookingStatus.COMPLETED.value == "COMPLETED"
    assert BookingStatus.CANCELLED.value == "CANCELLED"


def test_booking_status_contains_five_states():
    assert len(BookingStatus) == 5