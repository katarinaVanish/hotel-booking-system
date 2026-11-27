
import os
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.infrastructure.persistence.database import Base
from app.infrastructure.persistence.payment_model import PaymentModel
from app.infrastructure.persistence.repositories.sqlalchemy_payment_repository import (
    SQLAlchemyPaymentRepository,
)

from app.application.dto.payment_dto import (
    ProcessPaymentDTO,
    ProviderPaymentResultDTO,
    RefundResultDTO,
)


@pytest.fixture(scope="session")
def test_engine():
    database_url = os.getenv("TEST_DATABASE_URL")

    if not database_url:
        pytest.fail(
            "TEST_DATABASE_URL is not configured. "
            "Set it to a dedicated test database URL."
        )

    database_name = make_url(database_url).database

    if not database_name or not database_name.endswith("_test_db"):
        pytest.fail(
            "Integration tests must use a dedicated database "
            "whose name ends with '_test_db'."
        )

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
    )

    Base.metadata.create_all(bind=engine)

    yield engine

    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def repository(db_session):
    return SQLAlchemyPaymentRepository(db_session)


@pytest.fixture
def payment_data():
    return {
        "booking_id": uuid4(),
        "user_id": uuid4(),
        "amount": Decimal("15000.00"),
        "currency": "RUB",
    }


@pytest.fixture
def process_payment_dto(payment_data):
    return ProcessPaymentDTO(**payment_data)


@pytest.fixture
def payment_provider():
    from unittest.mock import MagicMock

    provider = MagicMock()

    provider.charge.return_value = ProviderPaymentResultDTO(
        transaction_id="test-transaction-123"
    )

    provider.refund.return_value = RefundResultDTO(
        refund_id=uuid4()
    )

    return provider


@pytest.fixture
def event_publisher():
    from unittest.mock import MagicMock

    return MagicMock()
