from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.persistence.database import get_db

from app.infrastructure.persistence.repositories.sqlalchemy_payment_repository import (
    SQLAlchemyPaymentRepository,
)

from app.infrastructure.external_services.mock_payment_provider import (
    MockPaymentProvider,
)

from app.infrastructure.messaging.logging_event_publisher import (
    LoggingEventPublisher,
)

from app.application.use_cases.process_payment import ProcessPayment
from app.application.use_cases.refund_payment import RefundPayment
from app.application.use_cases.get_payment import GetPayment


def get_payment_repository(
    db: Session = Depends(get_db),
):
    return SQLAlchemyPaymentRepository(db)


def get_payment_provider():
    return MockPaymentProvider()


def get_event_publisher():
    return LoggingEventPublisher()


def get_process_payment(
    repository=Depends(get_payment_repository),
    provider=Depends(get_payment_provider),
    publisher=Depends(get_event_publisher),
):
    return ProcessPayment(
        repository=repository,
        payment_provider=provider,
        event_publisher=publisher,
    )


def get_refund_payment(
    repository=Depends(get_payment_repository),
    provider=Depends(get_payment_provider),
    publisher=Depends(get_event_publisher),
):
    return RefundPayment(
        repository=repository,
        payment_provider=provider,
        event_publisher=publisher,
    )


def get_get_payment(
    repository=Depends(get_payment_repository),
):
    return GetPayment(repository=repository)