from abc import ABC, abstractmethod

from app.domain.entities.booking import Booking
from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.user_id import UserId


class BookingRepository(ABC):
    @abstractmethod
    def add(self, booking: Booking) -> None:
        pass

    @abstractmethod
    def get_by_id(
        self,
        booking_id: BookingId,
    ) -> Booking | None:
        pass

    @abstractmethod
    def get_by_user_id(
        self,
        user_id: UserId,
    ) -> list[Booking]:
        pass

    @abstractmethod
    def update(self, booking: Booking) -> None:
        pass
