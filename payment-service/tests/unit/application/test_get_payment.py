import pytest
from uuid import uuid4

from app.application.use_cases.get_payment import GetPayment
from app.domain.exceptions.payment_exceptions import PaymentNotFoundError
from app.domain.value_objects.payment_status import PaymentStatus


@pytest.fixture
def use_case(repository):
    return GetPayment(repository)


def test_get_payment_success(use_case, repository, payment):
    payment.mark_as_succeeded("transaction-123")
    repository.get_by_id.return_value = payment

    result = use_case.execute(payment.payment_id)

    assert result.payment_id == payment.payment_id
    assert result.booking_id == payment.booking_id
    assert result.user_id == payment.user_id
    assert result.amount == payment.amount
    assert result.currency == payment.currency
    assert result.status == PaymentStatus.SUCCEEDED
    assert result.provider_transaction_id == "transaction-123"

    repository.get_by_id.assert_called_once_with(payment.payment_id)


def test_get_payment_not_found(use_case, repository):
    payment_id = uuid4()
    repository.get_by_id.return_value = None

    with pytest.raises(PaymentNotFoundError):
        use_case.execute(payment_id)

    repository.get_by_id.assert_called_once_with(payment_id)