
import pytest

from decimal import Decimal
from uuid import uuid4

from app.domain.entities.payment import Payment
from app.domain.value_objects.payment_status import PaymentStatus

from app.application.use_cases.process_payment import ProcessPayment
from app.application.use_cases.get_payment import GetPayment
from app.application.use_cases.refund_payment import RefundPayment

from app.domain.exceptions.payment_exceptions import (
    PaymentAlreadyExistsError,
    PaymentNotFoundError,
    PaymentProviderError,
)


def test_process_payment_success(
    repository,
    payment_provider,
    event_publisher,
    process_payment_dto,
):
    use_case = ProcessPayment(
        repository,
        payment_provider,
        event_publisher,
    )

    result = use_case.execute(process_payment_dto)

    saved_payment = repository.get_by_booking_id(
        process_payment_dto.booking_id
    )

    assert saved_payment is not None
    assert result.payment_id == saved_payment.payment_id
    assert result.booking_id == process_payment_dto.booking_id
    assert result.user_id == process_payment_dto.user_id
    assert result.amount == Decimal("15000.00")
    assert result.currency == "RUB"
    assert result.status == PaymentStatus.SUCCEEDED
    assert result.provider_transaction_id == "test-transaction-123"

    payment_provider.charge.assert_called_once()
    event_publisher.publish.assert_called_once()


def test_process_payment_does_not_charge_twice(
    repository,
    payment_provider,
    event_publisher,
    process_payment_dto,
):
    use_case = ProcessPayment(
        repository,
        payment_provider,
        event_publisher,
    )

    first_result = use_case.execute(process_payment_dto)

    second_result = use_case.execute(process_payment_dto)

    assert first_result.payment_id == second_result.payment_id
    assert second_result.status == PaymentStatus.SUCCEEDED

    payment_provider.charge.assert_called_once()
    event_publisher.publish.assert_called_once()


def test_process_payment_already_exists(
    repository,
    payment_provider,
    event_publisher,
    process_payment_dto,
):
    existing_payment = Payment(
        booking_id=process_payment_dto.booking_id,
        user_id=process_payment_dto.user_id,
        amount=process_payment_dto.amount,
        currency=process_payment_dto.currency,
    )

    repository.add(existing_payment)

    use_case = ProcessPayment(
        repository,
        payment_provider,
        event_publisher,
    )

    with pytest.raises(PaymentAlreadyExistsError):
        use_case.execute(process_payment_dto)

    payment_provider.charge.assert_not_called()
    event_publisher.publish.assert_not_called()


def test_process_payment_provider_failure(
    repository,
    payment_provider,
    event_publisher,
    process_payment_dto,
):
    payment_provider.charge.side_effect = RuntimeError(
        "Insufficient funds"
    )

    use_case = ProcessPayment(
        repository,
        payment_provider,
        event_publisher,
    )

    with pytest.raises(PaymentProviderError):
        use_case.execute(process_payment_dto)

    saved_payment = repository.get_by_booking_id(
        process_payment_dto.booking_id
    )

    assert saved_payment is not None
    assert saved_payment.status == PaymentStatus.FAILED
    assert saved_payment.failure_reason == "Insufficient funds"

    payment_provider.charge.assert_called_once()
    event_publisher.publish.assert_called_once()


def test_get_payment_success(repository, payment_data):
    payment = Payment(**payment_data)

    repository.add(payment)

    use_case = GetPayment(repository)

    result = use_case.execute(payment.payment_id)

    assert result.payment_id == payment.payment_id
    assert result.booking_id == payment.booking_id
    assert result.user_id == payment.user_id
    assert result.amount == payment.amount
    assert result.currency == payment.currency
    assert result.status == PaymentStatus.PENDING


def test_get_payment_not_found(repository):
    use_case = GetPayment(repository)

    with pytest.raises(PaymentNotFoundError):
        use_case.execute(uuid4())


def test_refund_payment_success(
    repository,
    payment_provider,
    event_publisher,
    payment_data,
):
    payment = Payment(**payment_data)

    payment.mark_as_succeeded("transaction-123")

    repository.add(payment)
    repository.update(payment)

    use_case = RefundPayment(
        repository,
        payment_provider,
        event_publisher,
    )

    result = use_case.execute(payment.payment_id)

    saved_payment = repository.get_by_id(payment.payment_id)

    assert saved_payment is not None
    assert saved_payment.status == PaymentStatus.REFUNDED
    assert saved_payment.refund_id == result.refund_id
    assert saved_payment.refunded_at is not None

    payment_provider.refund.assert_called_once_with(
        transaction_id="transaction-123"
    )

    event_publisher.publish.assert_called_once()


def test_refund_payment_does_not_refund_twice(
    repository,
    payment_provider,
    event_publisher,
    payment_data,
):
    payment = Payment(**payment_data)

    payment.mark_as_succeeded("transaction-123")

    repository.add(payment)
    repository.update(payment)

    use_case = RefundPayment(
        repository,
        payment_provider,
        event_publisher,
    )

    first_result = use_case.execute(payment.payment_id)
    second_result = use_case.execute(payment.payment_id)

    assert first_result.refund_id == second_result.refund_id

    payment_provider.refund.assert_called_once()
    event_publisher.publish.assert_called_once()


def test_refund_payment_not_found(
    repository,
    payment_provider,
    event_publisher,
):
    use_case = RefundPayment(
        repository,
        payment_provider,
        event_publisher,
    )

    with pytest.raises(PaymentNotFoundError):
        use_case.execute(uuid4())

    payment_provider.refund.assert_not_called()
    event_publisher.publish.assert_not_called()
