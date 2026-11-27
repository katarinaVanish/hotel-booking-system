from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.domain.entities.booking import Booking
from app.domain.entities.guest import Guest
from app.domain.entities.cancellation_info import CancellationInfo

from app.domain.repositories.booking_repository import (
    BookingRepository,
)

from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.user_id import UserId
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.stay_period import StayPeriod
from app.domain.value_objects.money import Money

from app.infrastructure.persistence.booking_model import BookingModel
from app.infrastructure.persistence.guest_model import GuestModel


class SQLAlchemyBookingRepository(BookingRepository):

    def __init__(self, session: Session):
        self.session = session

    def add(self, booking: Booking) -> None:
        model = self._to_model(booking)

        self.session.add(model)
        self.session.flush()

    def get_by_id(
        self,
        booking_id: BookingId,
    ) -> Booking | None:

        stmt = (
            select(BookingModel)
            .options(selectinload(BookingModel.guests))
            .where(
                BookingModel.booking_id == booking_id.value
            )
        )

        model = self.session.scalar(stmt)

        if model is None:
            return None

        return self._to_domain(model)

    def get_by_user_id(
        self,
        user_id: UserId,
    ) -> list[Booking]:

        stmt = (
            select(BookingModel)
            .options(selectinload(BookingModel.guests))
            .where(
                BookingModel.user_id == user_id.value
            )
            .order_by(BookingModel.created_at.desc())
        )

        models = self.session.scalars(stmt).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def update(self, booking: Booking) -> None:

        stmt = (
            select(BookingModel)
            .options(selectinload(BookingModel.guests))
            .where(
                BookingModel.booking_id
                == booking.booking_id.value
            )
        )

        model = self.session.scalar(stmt)

        if model is None:
            raise ValueError("Booking not found")

        self._update_model(model, booking)

        self.session.flush()

    @staticmethod
    def _to_model(booking: Booking) -> BookingModel:

        model = BookingModel(
            booking_id=booking.booking_id.value,
            user_id=booking.user_id.value,
            room_id=booking.room_id.value,
            availability_reservation_id=(
                booking.availability_reservation_id
            ),
            check_in=booking.stay_period.check_in,
            check_out=booking.stay_period.check_out,
            total_price=booking.total_price.amount,
            currency=booking.total_price.currency,
            status=booking.status,
            payment_id=booking.payment_id,
            created_at=booking.created_at,
            updated_at=booking.updated_at,
        )

        model.guests = [
            GuestModel(
                guest_id=guest.guest_id,
                full_name=guest.full_name,
                email=guest.email,
                phone=guest.phone,
            )
            for guest in booking.guests
        ]

        if booking.cancellation_info is not None:
            model.cancellation_reason = (
                booking.cancellation_info.reason
            )
            model.cancelled_at = (
                booking.cancellation_info.cancelled_at
            )
            model.refund_id = (
                booking.cancellation_info.refund_id
            )

        return model

    @staticmethod
    def _update_model(
        model: BookingModel,
        booking: Booking,
    ) -> None:

        model.room_id = booking.room_id.value
        model.check_in = booking.stay_period.check_in
        model.check_out = booking.stay_period.check_out

        model.total_price = booking.total_price.amount
        model.currency = booking.total_price.currency

        model.availability_reservation_id = (
            booking.availability_reservation_id
        )

        model.status = booking.status
        model.payment_id = booking.payment_id
        model.updated_at = booking.updated_at

        model.cancellation_reason = None
        model.cancelled_at = None
        model.refund_id = None

        if booking.cancellation_info is not None:
            model.cancellation_reason = (
                booking.cancellation_info.reason
            )
            model.cancelled_at = (
                booking.cancellation_info.cancelled_at
            )
            model.refund_id = (
                booking.cancellation_info.refund_id
            )


    @staticmethod
    def _to_domain(model: BookingModel) -> Booking:

        guests = [
            Guest(
                guest_id=guest.guest_id,
                full_name=guest.full_name,
                email=guest.email,
                phone=guest.phone,
            )
            for guest in model.guests
        ]

        cancellation_info = None

        if model.cancellation_reason is not None:
            cancellation_info = CancellationInfo(
                reason=model.cancellation_reason,
                cancelled_at=model.cancelled_at,
                refund_id=model.refund_id,
            )

        return Booking(
            booking_id=BookingId(model.booking_id),
            user_id=UserId(model.user_id),
            room_id=RoomId(model.room_id),
            availability_reservation_id=(
                model.availability_reservation_id
            ),
            stay_period=StayPeriod(
                check_in=model.check_in,
                check_out=model.check_out,
            ),
            total_price=Money(
                amount=model.total_price,
                currency=model.currency,
            ),
            guests=guests,
            status=model.status,
            payment_id=model.payment_id,
            cancellation_info=cancellation_info,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )