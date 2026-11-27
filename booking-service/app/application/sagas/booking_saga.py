
from dataclasses import dataclass
from uuid import UUID, uuid4

from app.application.dto.booking_dto import CreateBookingDTO
from app.domain.entities.booking import Booking
from app.domain.entities.guest import Guest
from app.domain.value_objects.money import Money
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.stay_period import StayPeriod
from app.domain.value_objects.user_id import UserId
from app.domain.repositories.booking_repository import BookingRepository
from app.domain.value_objects.booking_id import BookingId


@dataclass
class BookingSagaResult:
    booking_id: UUID
    reservation_id: UUID
    payment_id: UUID
    status: str


class BookingSagaOrchestrator:

    def __init__(
        self,
        booking_repository: BookingRepository,
        availability_gateway,
        payment_gateway,
        outbox_repository,
    ):
        self.booking_repository = booking_repository
        self.availability_gateway = availability_gateway
        self.payment_gateway = payment_gateway
        self.outbox_repository = outbox_repository

    def execute(
        self,
        data: CreateBookingDTO,
    ) -> BookingSagaResult:

        reservation_id: UUID | None = None
        booking_id: BookingId | None = None
        payment_id: UUID | None = None

        # 1. Резервирование номера
        try:
            reservation = self.availability_gateway.reserve_room(
                room_id=data.room_id,
                start_date=data.check_in,
                end_date=data.check_out,
            )

            reservation_id = reservation.reservation_id

        except Exception as exc:
            raise RuntimeError(
                f"Saga failed at room reservation step: {exc}"
            ) from exc

        # 2. Создание бронирования
        try:
            stay_period = StayPeriod(
                check_in=data.check_in,
                check_out=data.check_out,
            )

            money = Money(
                amount=data.total_price,
                currency=data.currency,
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
                availability_reservation_id=reservation_id,
            )

            booking.start_payment()

            self.booking_repository.add(booking)

            # Сохраняем именно Value Object
            booking_id = booking.booking_id

        except Exception as exc:
            self._release_reservation(reservation_id)

            raise RuntimeError(
                f"Saga failed at booking creation step: {exc}"
            ) from exc

        # 3. Оплата
        try:
            payment_id = self.payment_gateway.process_payment(
                booking_id=booking_id.value,
                user_id=data.user_id,
                amount=data.total_price,
                currency=data.currency,
            )

        except Exception as exc:
            self._cancel_booking(booking_id)
            self._release_reservation(reservation_id)

            raise RuntimeError(
                f"Saga failed at payment step: {exc}"
            ) from exc

        # 4. Подтверждение резерва
        try:
            self.availability_gateway.confirm_reservation(
                reservation_id
            )

        except Exception as exc:
            self._refund_payment(payment_id)
            self._cancel_booking(booking_id)
            self._release_reservation(reservation_id)

            raise RuntimeError(
                f"Saga failed at reservation confirmation step: {exc}"
            ) from exc

        # 5. Подтверждение бронирования
        try:
            booking = self.booking_repository.get_by_id(
                booking_id
            )

            if booking is None:
                raise RuntimeError(
                    "Booking was not found during Saga confirmation"
                )

            booking.confirm(payment_id)

            self.booking_repository.update(booking)

            # Сохраняем событие в Outbox
            self.outbox_repository.add(
                event_id=uuid4(),
                aggregate_type="Booking",
                aggregate_id=booking.booking_id.value,
                event_type="BookingConfirmed",
                payload={
                    "booking_id": str(booking.booking_id.value),
                    "user_id": str(booking.user_id.value),
                    "room_id": str(booking.room_id.value),
                    "reservation_id": str(
                        booking.availability_reservation_id
                    ),
                    "payment_id": str(payment_id),
                    "check_in": booking.stay_period.check_in.isoformat(),
                    "check_out": booking.stay_period.check_out.isoformat(),
                    "total_price": str(booking.total_price.amount),
                    "currency": booking.total_price.currency,
                },
            )

        except Exception as exc:
            self._refund_payment(payment_id)
            self._release_reservation(reservation_id)
            self._cancel_booking(booking_id)

            raise RuntimeError(
                f"Saga failed at booking confirmation step: {exc}"
            ) from exc

        return BookingSagaResult(
            booking_id=booking_id.value,
            reservation_id=reservation_id,
            payment_id=payment_id,
            status="CONFIRMED",
        )

    # Компенсация

    def _release_reservation(
        self,
        reservation_id: UUID | None,
    ) -> None:
        if reservation_id is None:
            return

        try:
            self.availability_gateway.release_reservation(
                reservation_id
            )
        except Exception:
            pass

    def _refund_payment(
        self,
        payment_id: UUID | None,
    ) -> None:
        if payment_id is None:
            return

        try:
            self.payment_gateway.refund_payment(
                payment_id
            )
        except Exception:
            pass

    def _cancel_booking(
        self,
        booking_id: BookingId | None,
    ) -> None:
        if booking_id is None:
            return

        try:
            booking = self.booking_repository.get_by_id(
                booking_id
            )

            if booking is None:
                return

            if booking.status.name == "CONFIRMED":
                return

            from app.domain.entities.cancellation_info import (
                CancellationInfo,
            )

            cancellation_info = CancellationInfo(
                reason="Saga compensation",
                cancelled_at=datetime.now(timezone.utc),
                refund_id=None,
            )

            booking.cancel(cancellation_info)

            self.booking_repository.update(booking)

        except Exception:
            pass
