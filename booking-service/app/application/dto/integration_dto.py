from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from decimal import Decimal


@dataclass(frozen=True)
class AvailabilityReservationDTO:
    reservation_id: UUID
    expires_at: datetime


@dataclass(frozen=True)
class PaymentResultDTO:
    payment_id: UUID


@dataclass(frozen=True)
class RefundResultDTO:
    refund_id: UUID