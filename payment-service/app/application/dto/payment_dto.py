from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.domain.value_objects.payment_status import PaymentStatus


@dataclass(frozen=True)
class ProcessPaymentDTO:
    booking_id: UUID
    user_id: UUID
    amount: Decimal
    currency: str


@dataclass(frozen=True)
class PaymentDTO:
    payment_id: UUID
    booking_id: UUID
    user_id: UUID

    amount: Decimal
    currency: str
    status: PaymentStatus

    provider_transaction_id: str | None
    failure_reason: str | None

    refund_id: UUID | None
    refunded_at: datetime | None

    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ProviderPaymentResultDTO:
    transaction_id: str


@dataclass(frozen=True)
class RefundResultDTO:
    refund_id: UUID