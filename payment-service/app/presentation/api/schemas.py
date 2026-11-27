from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.value_objects.payment_status import PaymentStatus


class ProcessPaymentRequest(BaseModel):
    booking_id: UUID
    user_id: UUID
    amount: Decimal = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3)


class PaymentResponse(BaseModel):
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

    model_config = ConfigDict(from_attributes=True)


class RefundResponse(BaseModel):
    payment_id: UUID
    refund_id: UUID
    status: PaymentStatus