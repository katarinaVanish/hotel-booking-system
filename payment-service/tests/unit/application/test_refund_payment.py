import pytest
from uuid import uuid4

from app.application.use_cases.refund_payment import RefundPayment
from app.domain.exceptions.payment_exceptions import PaymentNotFoundError
from app.domain.value_objects.payment_status import PaymentStatus
from app.domain.events.payment_events import PaymentRefunded


@pytest.fixture
def use_case(repository, payment_provider, event_publisher):
    return RefundPayment(
        repository=repository,
        payment_provider=payment_provider,
        event_publisher=event_publisher,
    )


def test_refund_payment_success(
    use_case,
    repository,
    payment_provider,
    event_publisher,
    payment,
):
    payment.mark_as_succeeded("transaction-123")
    repository.get_by_id.return_value = payment

    result = use_case.execute(payment.payment_id)

    assert result.refund_id is not None
    assert payment.status == PaymentStatus.REFUNDED
    assert payment.refund_id == result.refund_id
    assert payment.refunded_at is not None

    payment_provider.refund.assert_called_once_with(
        transaction_id="transaction-123"
    )
    repository.update.assert_called_once_with(payment)

    event_publisher.publish.assert_called_once()
    event = event_publisher.publish.call_args[0][0]

    assert isinstance(event, PaymentRefunded)
    assert event.payment_id == payment.payment_id
    assert event.booking_id == payment.booking_id
    assert event.refund_id == result.refund_id


def test_refund_payment_not_found(
    use_case,
    repository,
    payment_provider,
    event_publisher,
):
    payment_id = uuid4()
    repository.get_by_id.return_value = None

    with pytest.raises(PaymentNotFoundError):
        use_case.execute(payment_id)

    payment_provider.refund.assert_not_called()
    repository.update.assert_not_called()
    event_publisher.publish.assert_not_called()


def test_refund_payment_idempotency(
    use_case,
    repository,
    payment_provider,
    event_publisher,
    payment,
):
    payment.mark_as_succeeded("transaction-123")
    refund_id = uuid4()
    payment.refund(refund_id)

    repository.get_by_id.return_value = payment

    result = use_case.execute(payment.payment_id)

    assert result.refund_id == refund_id

    payment_provider.refund.assert_not_called()
    repository.update.assert_not_called()
    event_publisher.publish.assert_not_called()