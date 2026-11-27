
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from app.application.dto.booking_dto import (
    CreateBookingDTO,
    GuestInputDTO,
)
from app.domain.entities.booking import Booking
from app.domain.entities.guest import Guest
from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.booking_status import BookingStatus
from app.domain.value_objects.money import Money
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.stay_period import StayPeriod
from app.domain.value_objects.user_id import UserId


@pytest.fixture
def booking_data():
    return CreateBookingDTO(
        user_id=uuid4(),
        room_id=uuid4(),
        check_in=date.today() + timedelta(days=10),
        check_out=date.today() + timedelta(days=15),
        total_price=Decimal("500.00"),
        currency="EUR",
        guests=[
            GuestInputDTO(
                full_name="Ivan Ivanov",
                email="ivan@example.com",
                phone="+49123456789",
            )
        ],
    )


@pytest.fixture
def booking():
    result = Booking(
        user_id=UserId(uuid4()),
        room_id=RoomId(uuid4()),
        stay_period=StayPeriod(
            check_in=date.today() + timedelta(days=10),
            check_out=date.today() + timedelta(days=15),
        ),
        total_price=Money(
            amount=Decimal("500.00"),
            currency="EUR",
        ),
        guests=[
            Guest(
                full_name="Ivan Ivanov",
                email="ivan@example.com",
            )
        ],
        availability_reservation_id=uuid4(),
    )
    return result


@pytest.fixture
def awaiting_payment_booking(booking):
    booking.start_payment()
    return booking


@pytest.fixture
def confirmed_booking(awaiting_payment_booking):
    awaiting_payment_booking.confirm(uuid4())
    return awaiting_payment_booking
