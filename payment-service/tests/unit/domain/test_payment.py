import pytest
from uuid import uuid4
from decimal import Decimal
from datetime import timezone

from app.domain.entities.payment import Payment
from app.domain.value_objects.payment_status import PaymentStatus
from app.domain.exceptions.payment_exceptions import (
    InvalidPaymentStateError,
)


def test_create_payment_success():
    payment = Payment(
        booking_id=uuid4(),
        user_id=uuid4(),
        amount=Decimal("1500.00"),
        currency="usd",
    )

    assert payment.amount == Decimal("1500.00")
    assert payment.currency == "USD"
    assert payment.status == PaymentStatus.PENDING
    assert payment.payment_id is not None
    assert payment.created_at.tzinfo is not None
    assert payment.updated_at.tzinfo is not None


@pytest.mark.parametrize(
    "amount",
    [
        Decimal("0"),
        Decimal("-100"),
    ],
)
def test_create_payment_with_invalid_amount(amount):
    with pytest.raises(
        ValueError,
        match="Payment amount must be greater than zero",
    ):
        Payment(
            booking_id=uuid4(),
            user_id=uuid4(),
            amount=amount,
            currency="USD",
        )


@pytest.mark.parametrize(
    "currency",
    [
        "",
        "US",
        "USDD",
    ],
)
def test_create_payment_with_invalid_currency(currency):
    with pytest.raises(
        ValueError,
        match="Currency must contain exactly 3 characters",
    ):
        Payment(
            booking_id=uuid4(),
            user_id=uuid4(),
            amount=Decimal("100.00"),
            currency=currency,
        )


def test_mark_as_succeeded(payment):
    payment.mark_as_succeeded("transaction-123")

    assert payment.status == PaymentStatus.SUCCEEDED
    assert payment.provider_transaction_id == "transaction-123"
    assert payment.updated_at.tzinfo is not None


def test_mark_as_failed(payment):
    payment.mark_as_failed("Insufficient funds")

    assert payment.status == PaymentStatus.FAILED
    assert payment.failure_reason == "Insufficient funds"


def test_refund_successful_payment(payment):
    payment.mark_as_succeeded("transaction-123")

    refund_id = uuid4()
    payment.refund(refund_id)

    assert payment.status == PaymentStatus.REFUNDED
    assert payment.refund_id == refund_id
    assert payment.refunded_at is not None
    assert payment.refunded_at.tzinfo == timezone.utc


def test_cannot_mark_succeeded_payment_as_succeeded_again(payment):
    payment.mark_as_succeeded("transaction-123")

    with pytest.raises(InvalidPaymentStateError):
        payment.mark_as_succeeded("transaction-456")


def test_cannot_mark_failed_payment_as_failed_again(payment):
    payment.mark_as_failed("Provider error")

    with pytest.raises(InvalidPaymentStateError):
        payment.mark_as_failed("Another error")


def test_cannot_mark_succeeded_payment_as_failed(payment):
    payment.mark_as_succeeded("transaction-123")

    with pytest.raises(InvalidPaymentStateError):
        payment.mark_as_failed("Provider error")


def test_cannot_refund_pending_payment(payment):
    with pytest.raises(InvalidPaymentStateError):
        payment.refund(uuid4())


def test_cannot_refund_failed_payment(payment):
    payment.mark_as_failed("Insufficient funds")

    with pytest.raises(InvalidPaymentStateError):
        payment.refund(uuid4())


def test_cannot_refund_payment_twice(payment):
    payment.mark_as_succeeded("transaction-123")
    payment.refund(uuid4())

    with pytest.raises(InvalidPaymentStateError):
        payment.refund(uuid4())