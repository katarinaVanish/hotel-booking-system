# tests/unit/conftest.py

import pytest
from uuid import uuid4
from decimal import Decimal
from unittest.mock import MagicMock

from app.domain.entities.payment import Payment
from app.domain.value_objects.payment_status import PaymentStatus
from app.application.dto.payment_dto import (
    ProcessPaymentDTO,
    ProviderPaymentResultDTO,
    RefundResultDTO,
)


@pytest.fixture
def payment():
    return Payment(
        booking_id=uuid4(),
        user_id=uuid4(),
        amount=Decimal("1500.00"),
        currency="USD",
    )


@pytest.fixture
def process_payment_dto(payment):
    return ProcessPaymentDTO(
        booking_id=payment.booking_id,
        user_id=payment.user_id,
        amount=payment.amount,
        currency=payment.currency,
    )


@pytest.fixture
def repository():
    mock_repository = MagicMock()

    mock_repository.get_by_booking_id.return_value = None
    mock_repository.get_by_id.return_value = None

    return mock_repository


@pytest.fixture
def payment_provider():
    provider = MagicMock()
    provider.charge.return_value = ProviderPaymentResultDTO(
        transaction_id="transaction-123"
    )
    provider.refund.return_value = RefundResultDTO(
        refund_id=uuid4()
    )
    return provider


@pytest.fixture
def event_publisher():
    return MagicMock()