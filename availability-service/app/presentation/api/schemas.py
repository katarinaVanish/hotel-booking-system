from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator

from app.domain.value_objects.availability_status import AvailabilityStatus


class AvailabilityCheckResponse(BaseModel):
    room_id: UUID
    start_date: date
    end_date: date
    is_available: bool


class ReservationCreateRequest(BaseModel):
    room_id: UUID
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date >= self.end_date:
            raise ValueError("start_date must be earlier than end_date")
        return self


class ReservationResponse(BaseModel):
    reservation_id: UUID
    room_id: UUID
    start_date: date
    end_date: date
    status: AvailabilityStatus
    expires_at: datetime

    model_config = ConfigDict(from_attributes=True)