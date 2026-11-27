
import os
from pathlib import Path
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from dotenv import load_dotenv
from sqlalchemy import event
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

# Загружаем настройки тестовой БД ДО импорта приложения и engine.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env.test", override=True)

test_database_url = os.getenv("TEST_DATABASE_URL")

if not test_database_url:
    raise RuntimeError(
        "TEST_DATABASE_URL не найден. "
        "Проверь файл .env.test в корне проекта."
    )

# Приложение будет использовать только тестовую БД.
os.environ["DATABASE_URL"] = test_database_url

from sqlalchemy.engine import make_url

database_name = "hotel_booking_test_db"

# Импортируем Base и engine после установки DATABASE_URL.
from app.infrastructure.persistence.database import Base, engine

# Регистрируем все модели в metadata.
from app.infrastructure.persistence.booking_model import BookingModel
from app.infrastructure.persistence.guest_model import GuestModel
from app.infrastructure.persistence.outbox_event_model import OutboxEventModel

# Импортируем зависимости и приложение.
from app.main import app
from app.infrastructure.persistence.database import get_db

from app.domain.entities.booking import Booking
from app.domain.entities.guest import Guest
from app.domain.value_objects.user_id import UserId
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.stay_period import StayPeriod
from app.domain.value_objects.money import Money


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    """Создаёт таблицы в тестовой БД перед запуском тестов."""
    Base.metadata.create_all(bind=engine)

    yield

    # Таблицы оставляем, очищаем данные транзакциями отдельных тестов.


@pytest.fixture
def db_session(create_test_tables):
    """
    Создаёт отдельную транзакцию для каждого теста.
    Все изменения откатываются после завершения теста,
    даже если внутри приложения вызывается commit().
    """
    connection = engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        expire_on_commit=False,
    )

    session.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def restart_savepoint(session, transaction):
        if transaction.nested and not transaction._parent.nested:
            session.begin_nested()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    """HTTP-клиент FastAPI с подключением к тестовой БД."""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def booking():
    """Тестовое бронирование с одним гостем."""

    check_in = date.today() + timedelta(days=10)
    check_out = check_in + timedelta(days=3)

    guest = Guest(
        guest_id=uuid4(),
        full_name="Test Guest",
        email="test@example.com",
        phone="+49123456789",
    )

    return Booking(
        user_id=UserId(uuid4()),
        room_id=RoomId(uuid4()),
        stay_period=StayPeriod(
            check_in=check_in,
            check_out=check_out,
        ),
        total_price=Money(
            amount=Decimal("300.00"),
            currency="EUR",
        ),
        guests=[guest],
        availability_reservation_id=uuid4(),
    )
