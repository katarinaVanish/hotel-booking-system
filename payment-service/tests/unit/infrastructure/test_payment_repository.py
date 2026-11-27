import pytest
from uuid import uuid4
from decimal import Decimal
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

from app.domain.entities.payment import Payment
from app.domain.value_objects.payment_status import PaymentStatus
from app.infrastructure.persistence.repositories.sqlalchemy_payment_repository import (
    SQLAlchemyPaymentRepository,
)


@pytest.fixture
def session():
    return MagicMock()


@pytest.fixture
def repository(session):
    return SQLAlchemyPaymentRepository(session)


@pytest.fixture
def payment_model(payment):
    return SimpleNamespace(
        payment_id=payment.payment_id,
        booking_id=payment.booking_id,
        user_id=payment.user_id,
        amount=payment.amount,
        currency=payment.currency,
        status=payment.status,
        provider_transaction_id=payment.provider_transaction_id,
        failure_reason=payment.failure_reason,
        refund_id=payment.refund_id,
        refunded_at=payment.refunded_at,
        created_at=payment.created_at,
        updated_at=payment.updated_at,
    )


def test_add_payment(repository, session, payment):
    repository.add(payment)

    session.add.assert_called_once()
    session.flush.assert_called_once()

    model = session.add.call_args[0][0]

    assert model.payment_id == payment.payment_id
    assert model.booking_id == payment.booking_id
    assert model.user_id == payment.user_id
    assert model.amount == payment.amount
    assert model.currency == payment.currency
    assert model.status == PaymentStatus.PENDING


def test_get_payment_by_id(repository, session, payment_model):
    session.scalar.return_value = payment_model

    result = repository.get_by_id(payment_model.payment_id)

    assert isinstance(result, Payment)
    assert result.payment_id == payment_model.payment_id
    assert result.booking_id == payment_model.booking_id
    assert result.user_id == payment_model.user_id
    assert result.amount == payment_model.amount
    assert result.currency == payment_model.currency
    assert result.status == payment_model.status


def test_get_payment_by_id_not_found(repository, session):
    session.scalar.return_value = None

    result = repository.get_by_id(uuid4())

    assert result is None


def test_get_payment_by_booking_id(repository, session, payment_model):
    session.scalar.return_value = payment_model

    result = repository.get_by_booking_id(payment_model.booking_id)

    assert isinstance(result, Payment)
    assert result.booking_id == payment_model.booking_id


def test_get_payment_by_booking_id_not_found(repository, session):
    session.scalar.return_value = None

    result = repository.get_by_booking_id(uuid4())

    assert result is None


def test_update_payment(repository, session, payment):
    model = SimpleNamespace(
        payment_id=payment.payment_id,
        status=PaymentStatus.PENDING,
        provider_transaction_id=None,
        failure_reason=None,
        refund_id=None,
        refunded_at=None,
        updated_at=payment.updated_at,
    )

    session.get.return_value = model

    payment.mark_as_succeeded("transaction-123")

    repository.update(payment)

    assert model.status == PaymentStatus.SUCCEEDED
    assert model.provider_transaction_id == "transaction-123"
    assert model.failure_reason is None

    session.get.assert_called_once()
    session.flush.assert_called_once()


def test_update_payment_with_refund(repository, session, payment):
    model = SimpleNamespace(
        payment_id=payment.payment_id,
        status=PaymentStatus.PENDING,
        provider_transaction_id=None,
        failure_reason=None,
        refund_id=None,
        refunded_at=None,
        updated_at=payment.updated_at,
    )

    session.get.return_value = model

    payment.mark_as_succeeded("transaction-123")
    refund_id = uuid4()
    payment.refund(refund_id)

    repository.update(payment)

    assert model.status == PaymentStatus.REFUNDED
    assert model.refund_id == refund_id
    assert model.refunded_at is not None


def test_update_payment_not_found(repository, session, payment):
    session.get.return_value = None

    with pytest.raises(
        ValueError,
        match="Payment record does not exist",
    ):
        repository.update(payment)

    session.flush.assert_not_called()