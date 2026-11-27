
import os

import pytest
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient


# TEST_DATABASE_URL обязательно задаётся отдельно от рабочей БД.
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError(
        "TEST_DATABASE_URL is not set. "
        "Set it to the PostgreSQL test database URL."
    )


# Настраиваем окружение ДО импорта приложения.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["JWT_SECRET_KEY"] = "integration-test-secret-key"
os.environ["BOOTSTRAP_ADMIN_EMAIL"] = ""
os.environ["BOOTSTRAP_ADMIN_PASSWORD"] = ""


from app.infrastructure.persistence.database import engine
from app.infrastructure.persistence.base import Base
from app.infrastructure.persistence import sqlalchemy_user_repository

# Импортируем модель, чтобы она зарегистрировалась в Base.metadata.
from app.infrastructure.persistence.user_model import UserModel

from app.main import app

from app.infrastructure.security.argon2_password_hasher import (
    Argon2PasswordHasher
)

from app.infrastructure.security.jwt_token_service import (
    JWTTokenService
)

from app.config.settings import settings

from app.infrastructure.persistence.sqlalchemy_user_repository import (
    SQLAlchemyUserRepository
)


class RecordingEventPublisher:
    """Сохраняет опубликованные события для проверки в тестах."""

    def __init__(self):
        self.events = []

    def publish(self, event):
        self.events.append(event)


@pytest.fixture(scope="session", autouse=True)
def prepare_database():
    """
    Создаёт таблицы в отдельной тестовой БД.
    """

    Base.metadata.create_all(bind=engine)

    yield


@pytest.fixture
def db_session(monkeypatch):
    """
    Создаёт внешнюю транзакцию для каждого теста.

    Все commit() внутри репозитория будут работать через SAVEPOINT.
    В конце теста внешняя транзакция откатывается.
    """

    connection = engine.connect()
    transaction = connection.begin()

    test_session_factory = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )

    monkeypatch.setattr(
        sqlalchemy_user_repository,
        "SessionLocal",
        test_session_factory
    )

    yield

    transaction.rollback()
    connection.close()


@pytest.fixture
def repository(db_session):
    return SQLAlchemyUserRepository()


@pytest.fixture
def password_hasher():
    return Argon2PasswordHasher()


@pytest.fixture
def token_service():
    return JWTTokenService(
        secret_key=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
        expire_minutes=settings.JWT_EXPIRE_MINUTES
    )


@pytest.fixture
def event_publisher():
    return RecordingEventPublisher()


@pytest.fixture
def client(db_session):
    """
    Запускает FastAPI через TestClient.

    db_session создаётся до запуска приложения,
    поэтому репозиторий уже использует тестовую БД.
    """

    with TestClient(app) as test_client:
        yield test_client
