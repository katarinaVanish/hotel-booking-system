from abc import ABC, abstractmethod
from datetime import datetime

from app.domain.entities.room_availability import RoomAvailability
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.reservation_id import ReservationId
from app.domain.value_objects.date_range import DateRange


class RoomAvailabilityRepository(ABC):

    @abstractmethod
    def add(self, availability: RoomAvailability) -> None:
        pass

    @abstractmethod
    def get_by_reservation_id(
        self,
        reservation_id: ReservationId
    ) -> RoomAvailability | None:
        pass

    @abstractmethod
    def find_active_overlapping(
        self,
        room_id: RoomId,
        date_range: DateRange
    ) -> list[RoomAvailability]:
        pass

    @abstractmethod
    def get_expired_reservations(
        self,
        current_time: datetime
    ) -> list[RoomAvailability]:
        pass

    @abstractmethod
    def update(self, availability: RoomAvailability) -> None:
        pass