
from app.application.dto.booking_dto import (
    CreateBookingDTO,
)
from app.domain.entities.booking import Booking
from app.domain.entities.guest import Guest
from app.domain.value_objects.money import Money
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.stay_period import StayPeriod
from app.domain.value_objects.user_id import UserId
from app.domain.repositories.booking_repository import (
    BookingRepository,
)
from app.infrastructure.persistence.repositories.outbox_repository import (
    OutboxRepository,
)


class CreateBooking:

    def __init__(
        self,
        repository: BookingRepository,
        availability_gateway,
        db,
    ):
        self.repository = repository
        self.availability_gateway = availability_gateway
        self.db = db

    def execute(
        self,
        data: CreateBookingDTO,
    ):

        stay_period = StayPeriod(
            check_in=data.check_in,
            check_out=data.check_out,
        )

        money = Money(
            amount=data.total_price,
            currency=data.currency,
        )

        reservation = (
            self.availability_gateway.reserve_room(
                room_id=data.room_id,
                start_date=data.check_in,
                end_date=data.check_out,
            )
        )

        booking = Booking(
            user_id=UserId(data.user_id),
            room_id=RoomId(data.room_id),
            stay_period=stay_period,
            total_price=money,
            guests=[
                Guest(
                    full_name=guest.full_name,
                    email=guest.email,
                    phone=guest.phone,
                )
                for guest in data.guests
            ],
            availability_reservation_id=(
                reservation.reservation_id
            ),
        )

        booking.start_payment()

        try:
            self.repository.add(booking)

            outbox = OutboxRepository(self.db)

            outbox.add(
                event_id=booking.booking_id.value,
                event_type="booking.created",
                aggregate_type="booking",
                aggregate_id=booking.booking_id.value,
                payload={
                    "event_id": str(
                        booking.booking_id.value
                    ),
                    "event_type": "booking.created",
                    "booking_id": str(
                        booking.booking_id.value
                    ),
                    "user_id": str(
                        data.user_id
                    ),
                    "room_id": str(
                        data.room_id
                    ),
                },
            )

            self.db.commit()

        except Exception:

            self.db.rollback()

            self.availability_gateway.release_reservation(
                reservation.reservation_id
            )

            raise

        return booking