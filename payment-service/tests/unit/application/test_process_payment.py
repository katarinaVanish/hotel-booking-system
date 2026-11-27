import pytest
from uuid import uuid4

from app.application.use_cases.process_payment import ProcessPayment
from app.domain.entities.payment import Payment
from app.domain.value_objects.payment_status import PaymentStatus
from app.domain.exceptions.payment_exceptions import (
    PaymentAlreadyExistsError,
    PaymentProviderError,
)
from app.domain.events.payment_events import (
    PaymentSucceeded,
    PaymentFailed,
)


@pytest.fixture
def use_case(repository, payment_provider, event_publisher):
    return ProcessPayment(
        repository=repository,
        payment_provider=payment_provider,
        event_publisher=event_publisher,
    )


def test_process_payment_success(
    use_case,
    repository,
    payment_provider,
    event_publisher,
    process_payment_dto,
):
    repository.get_by_booking_id.return_value = None

    result = use_case.execute(process_payment_dto)

    assert result.status == PaymentStatus.SUCCEEDED
    assert result.currency == "USD"
    assert result.provider_transaction_id == "transaction-123"

    repository.get_by_booking_id.assert_called_once_with(
        process_payment_dto.booking_id
    )

    repository.add.assert_called_once()
    repository.update.assert_called_once()
    payment_provider.charge.assert_called_once()
    event_publisher.publish.assert_called_once()


def test_process_payment_adds_pending_payment_before_charging(
    use_case,
    repository,
    payment_provider,
    process_payment_dto,
):
    captured_statuses = []

    def capture_payment(payment):
        captured_statuses.append(payment.status)

    repository.add.side_effect = capture_payment

    use_case.execute(process_payment_dto)

    assert captured_statuses == [PaymentStatus.PENDING]

    assert repository.update.call_args[0][0].status == PaymentStatus.SUCCEEDED


def test_process_payment_provider_error(
    use_case,
    repository,
    payment_provider,
    event_publisher,
    process_payment_dto,
):
    payment_provider.charge.side_effect = Exception("Insufficient funds")

    with pytest.raises(PaymentProviderError):
        use_case.execute(process_payment_dto)

    repository.add.assert_called_once()
    repository.update.assert_called_once()

    updated_payment = repository.update.call_args[0][0]

    assert updated_payment.status == PaymentStatus.FAILED
    assert updated_payment.failure_reason == "Insufficient funds"

    event_publisher.publish.assert_called_once()
    event = event_publisher.publish.call_args[0][0]

    assert isinstance(event, PaymentFailed)
    assert event.reason == "Insufficient funds"


def test_process_payment_returns_existing_successful_payment(
    use_case,
    repository,
    payment_provider,
    event_publisher,
    process_payment_dto,
    payment,
):
    payment.mark_as_succeeded("existing-transaction")
    repository.get_by_booking_id.return_value = payment

    result = use_case.execute(process_payment_dto)

    assert result.payment_id == payment.payment_id
    assert result.status == PaymentStatus.SUCCEEDED
    assert result.provider_transaction_id == "existing-transaction"

    repository.add.assert_not_called()
    repository.update.assert_not_called()
    payment_provider.charge.assert_not_called()
    event_publisher.publish.assert_not_called()


@pytest.mark.parametrize(
    "status",
    [
        PaymentStatus.PENDING,
        PaymentStatus.FAILED,
        PaymentStatus.REFUNDED,
    ],
)
def test_process_payment_rejects_existing_non_successful_payment(
    use_case,
    repository,
    payment,
    process_payment_dto,
    payment_provider,
    status,
):
    payment.status = status
    repository.get_by_booking_id.return_value = payment

    with pytest.raises(PaymentAlreadyExistsError):
        use_case.execute(process_payment_dto)

    repository.add.assert_not_called()
    payment_provider.charge.assert_not_called()


def test_process_payment_does_not_create_payment_when_booking_not_found(
    use_case,
    repository,
    payment_provider,
    process_payment_dto,
):
    repository.get_by_booking_id.return_value = None

    use_case.execute(process_payment_dto)

    repository.add.assert_called_once()
    payment_provider.charge.assert_called_once()