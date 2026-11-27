from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from app.domain.value_objects.payment_status import PaymentStatus
from app.domain.exceptions.payment_exceptions import InvalidPaymentStateError


@dataclass
class Payment:
    booking_id: UUID
    user_id: UUID
    amount: Decimal
    currency: str

    payment_id: UUID = field(default_factory=uuid4)
    status: PaymentStatus = PaymentStatus.PENDING

    provider_transaction_id: str | None = None
    failure_reason: str | None = None

    refund_id: UUID | None = None
    refunded_at: datetime | None = None

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):
        if self.amount <= 0:
            raise ValueError("Payment amount must be greater than zero")

        self.currency = self.currency.upper()

        if len(self.currency) != 3:
            raise ValueError("Currency must contain exactly 3 characters")

    def mark_as_succeeded(self, transaction_id: str):
        if self.status != PaymentStatus.PENDING:
            raise InvalidPaymentStateError(
                "Only pending payments can be completed"
            )

        self.status = PaymentStatus.SUCCEEDED
        self.provider_transaction_id = transaction_id
        self.updated_at = datetime.now(timezone.utc)

    def mark_as_failed(self, reason: str):
        if self.status != PaymentStatus.PENDING:
            raise InvalidPaymentStateError(
                "Only pending payments can be marked as failed"
            )

        self.status = PaymentStatus.FAILED
        self.failure_reason = reason
        self.updated_at = datetime.now(timezone.utc)

    def refund(self, refund_id: UUID):
        if self.status != PaymentStatus.SUCCEEDED:
            raise InvalidPaymentStateError(
                "Only successful payments can be refunded"
            )

        self.status = PaymentStatus.REFUNDED
        self.refund_id = refund_id
        self.refunded_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)