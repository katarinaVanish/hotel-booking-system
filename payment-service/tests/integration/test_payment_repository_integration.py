
from decimal import Decimal
from uuid import uuid4

from app.domain.entities.payment import Payment
from app.domain.value_objects.payment_status import PaymentStatus


def create_payment():
    return Payment(
        booking_id=uuid4(),
        user_id=uuid4(),
        amount=Decimal("15000.00"),
        currency="RUB",
    )


def test_add_and_get_payment(repository):
    payment = create_payment()

    repository.add(payment)

    saved_payment = repository.get_by_id(payment.payment_id)

    assert saved_payment is not None
    assert saved_payment.payment_id == payment.payment_id
    assert saved_payment.booking_id == payment.booking_id
    assert saved_payment.user_id == payment.user_id
    assert saved_payment.amount == Decimal("15000.00")
    assert saved_payment.currency == "RUB"
    assert saved_payment.status == PaymentStatus.PENDING


def test_get_payment_not_found(repository):
    payment = repository.get_by_id(uuid4())

    assert payment is None


def test_get_payment_by_booking_id(repository):
    payment = create_payment()

    repository.add(payment)

    saved_payment = repository.get_by_booking_id(
        payment.booking_id
    )

    assert saved_payment is not None
    assert saved_payment.payment_id == payment.payment_id
    assert saved_payment.booking_id == payment.booking_id


def test_get_payment_by_booking_id_not_found(repository):
    payment = repository.get_by_booking_id(uuid4())

    assert payment is None


def test_update_payment_to_succeeded(repository):
    payment = create_payment()

    repository.add(payment)

    payment.mark_as_succeeded("transaction-123")

    repository.update(payment)

    saved_payment = repository.get_by_id(payment.payment_id)

    assert saved_payment.status == PaymentStatus.SUCCEEDED
    assert saved_payment.provider_transaction_id == "transaction-123"
    assert saved_payment.failure_reason is None


def test_update_payment_to_failed(repository):
    payment = create_payment()

    repository.add(payment)

    payment.mark_as_failed("Insufficient funds")

    repository.update(payment)

    saved_payment = repository.get_by_id(payment.payment_id)

    assert saved_payment.status == PaymentStatus.FAILED
    assert saved_payment.failure_reason == "Insufficient funds"


def test_update_payment_to_refunded(repository):
    payment = create_payment()

    repository.add(payment)

    payment.mark_as_succeeded("transaction-123")

    repository.update(payment)

    refund_id = uuid4()

    payment.refund(refund_id)

    repository.update(payment)

    saved_payment = repository.get_by_id(payment.payment_id)

    assert saved_payment.status == PaymentStatus.REFUNDED
    assert saved_payment.refund_id == refund_id
    assert saved_payment.refunded_at is not None
