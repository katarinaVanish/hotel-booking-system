from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from app.domain.value_objects.availability_status import AvailabilityStatus


@dataclass(frozen=True)
class AvailabilityCheckResult:
    room_id: UUID
    start_date: date
    end_date: date
    is_available: bool


@dataclass(frozen=True)
class ReservationResult:
    reservation_id: UUID
    room_id: UUID
    start_date: date
    end_date: date
    status: AvailabilityStatus
    expires_at: datetime