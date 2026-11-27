from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from app.application.dto.integration_dto import (
    AvailabilityReservationDTO,
)


class AvailabilityGateway(ABC):

    @abstractmethod
    def reserve_room(
        self,
        room_id: UUID,
        start_date: date,
        end_date: date,
    ) -> AvailabilityReservationDTO:
        pass

    @abstractmethod
    def confirm_reservation(
        self,
        reservation_id: UUID,
    ) -> None:
        pass

    @abstractmethod
    def release_reservation(
        self,
        reservation_id: UUID,
    ) -> None:
        pass