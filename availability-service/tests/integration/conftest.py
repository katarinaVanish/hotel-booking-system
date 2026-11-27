import os
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from sqlalchemy import create_engine, text
from app.domain.value_objects.room_id import RoomId


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError(
        "TEST_DATABASE_URL environment variable is not set"
    )

if "hotel_availability_test_db" not in TEST_DATABASE_URL:
    raise RuntimeError(
        "Integration tests must use hotel_availability_test_db"
    )


# Важно:
# DATABASE_URL должен быть установлен ДО импорта app.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL


from app.infrastructure.persistence.database import Base
from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.room_availability_model import (
    RoomAvailabilityModel,
)
from app.infrastructure.persistence.repositories.room_availability_repository import (
    SQLAlchemyRoomAvailabilityRepository,
)
from app.main import app


engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    with engine.begin() as connection:
        connection.execute(
            text("CREATE EXTENSION IF NOT EXISTS btree_gist")
        )

    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(create_test_tables):
    """
    Отдельная транзакция для каждого теста.
    После теста все изменения откатываются.
    """
    connection = engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        expire_on_commit=False,
    )

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def repository(db_session):
    return SQLAlchemyRoomAvailabilityRepository(db_session)


@pytest.fixture
def room_id():
    return uuid4()


@pytest.fixture
def date_range():
    from datetime import date

    from app.domain.value_objects.date_range import DateRange

    return DateRange(
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 5),
    )


@pytest.fixture
def reservation(room_id, date_range):
    from datetime import datetime, timedelta, timezone

    from app.domain.entities.room_availability import RoomAvailability

    return RoomAvailability(
        room_id=RoomId(room_id),
        date_range=date_range,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=15),
    )


@pytest.fixture
def client(db_session, monkeypatch):
    """
    FastAPI TestClient с подменой обычной БД на тестовую Session.
    """

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()