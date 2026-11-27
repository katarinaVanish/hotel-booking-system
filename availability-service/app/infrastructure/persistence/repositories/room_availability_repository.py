from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session
from psycopg.types.range import Range

from app.domain.entities.room_availability import RoomAvailability
from app.domain.repositories.room_availability_repository import (
    RoomAvailabilityRepository,
)
from app.domain.value_objects.availability_status import AvailabilityStatus
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.reservation_id import ReservationId
from app.domain.value_objects.room_id import RoomId

from app.infrastructure.persistence.room_availability_model import (
    RoomAvailabilityModel,
)


class SQLAlchemyRoomAvailabilityRepository(
    RoomAvailabilityRepository
):

    def __init__(self, session: Session):
        self.session = session

    def add(self, availability: RoomAvailability) -> None:
        model = self._to_model(availability)

        self.session.add(model)
        self.session.flush()

    def get_by_reservation_id(
        self,
        reservation_id: ReservationId,
    ) -> RoomAvailability | None:

        stmt = select(RoomAvailabilityModel).where(
            RoomAvailabilityModel.reservation_id
            == reservation_id.value
        )

        model = self.session.scalar(stmt)

        if model is None:
            return None

        return self._to_domain(model)

    def find_active_overlapping(
        self,
        room_id: RoomId,
        date_range: DateRange,
    ) -> list[RoomAvailability]:

        requested_range = Range(
            date_range.start_date,
            date_range.end_date,
            bounds="[)",
        )

        stmt = select(RoomAvailabilityModel).where(
            RoomAvailabilityModel.room_id == room_id.value,
            RoomAvailabilityModel.date_range.op("&&")(
                requested_range
            ),
            RoomAvailabilityModel.status.in_(
                [
                    AvailabilityStatus.RESERVED,
                    AvailabilityStatus.CONFIRMED,
                ]
            ),
        )

        models = self.session.scalars(stmt).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def get_expired_reservations(
        self,
        current_time: datetime,
    ) -> list[RoomAvailability]:

        stmt = select(RoomAvailabilityModel).where(
            RoomAvailabilityModel.status
            == AvailabilityStatus.RESERVED,
            RoomAvailabilityModel.expires_at
            <= current_time,
        )

        models = self.session.scalars(stmt).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def update(
        self,
        availability: RoomAvailability,
    ) -> None:

        stmt = select(RoomAvailabilityModel).where(
            RoomAvailabilityModel.reservation_id
            == availability.reservation_id.value
        )

        model = self.session.scalar(stmt)

        if model is None:
            raise ValueError(
                "Reservation not found"
            )

        self._update_model(model, availability)

        self.session.flush()

    @staticmethod
    def _to_model(
        availability: RoomAvailability,
    ) -> RoomAvailabilityModel:

        return RoomAvailabilityModel(
            reservation_id=availability.reservation_id.value,
            room_id=availability.room_id.value,
            date_range=Range(
                availability.date_range.start_date,
                availability.date_range.end_date,
                bounds="[)",
            ),
            status=availability.status,
            expires_at=availability.expires_at,
            created_at=availability.created_at,
            updated_at=availability.updated_at,
        )

    @staticmethod
    def _update_model(
        model: RoomAvailabilityModel,
        availability: RoomAvailability,
    ) -> None:

        model.status = availability.status
        model.expires_at = availability.expires_at
        model.updated_at = availability.updated_at

    @staticmethod
    def _to_domain(
        model: RoomAvailabilityModel,
    ) -> RoomAvailability:

        return RoomAvailability(
            room_id=RoomId(model.room_id),
            date_range=DateRange(
                start_date=model.date_range.lower,
                end_date=model.date_range.upper,
            ),
            expires_at=model.expires_at,
            reservation_id=ReservationId(
                model.reservation_id
            ),
            status=model.status,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )