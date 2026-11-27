
import os
from unittest.mock import MagicMock

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from fastapi.testclient import TestClient


# --------------------------------------------------
# 1. Проверяем, что используется именно тестовая БД
# --------------------------------------------------

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError(
        "TEST_DATABASE_URL is not set. "
        "Set it before running integration tests."
    )

database_name = make_url(TEST_DATABASE_URL).database

if database_name != "hotel_catalog_test_db":
    raise RuntimeError(
        "Integration tests can only run against "
        "hotel_catalog_test_db. "
        f"Current database: {database_name}"
    )

# Settings приложения прочитает именно тестовый URL.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL


# --------------------------------------------------
# 2. Импортируем приложение и SQLAlchemy-модели
# --------------------------------------------------

from app.infrastructure.persistence.base import Base
from app.infrastructure.persistence.hotel_model import HotelModel
from app.infrastructure.persistence.database import get_db

from app.infrastructure.persistence.repositories.sqlalchemy_hotel_repository import (
    SQLAlchemyHotelRepository,
)

from app.infrastructure.cache.cached_hotel_repository import (
    CachedHotelRepository,
)

from app.domain.entities.hotel import Hotel

import app.presentation.api.dependencies as api_dependencies
import app.main as main_module


# --------------------------------------------------
# 3. Создаём engine тестовой базы данных
# --------------------------------------------------

engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# --------------------------------------------------
# 4. Тестовая SQLAlchemy-сессия
# --------------------------------------------------

@pytest.fixture
def db_session():
    connection = engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


# --------------------------------------------------
# 5. Тестовый Redis
# --------------------------------------------------

@pytest.fixture
def fake_redis():
    redis = MagicMock()

    redis.get.return_value = None
    redis.setex.return_value = True
    redis.delete.return_value = 0
    redis.ping.return_value = True
    redis.close.return_value = None

    return redis


# --------------------------------------------------
# 6. Настоящий SQLAlchemy-репозиторий
# --------------------------------------------------

@pytest.fixture
def hotel_repository(db_session):
    return SQLAlchemyHotelRepository(db_session)


# --------------------------------------------------
# 7. Репозиторий с тестовым Redis
# --------------------------------------------------

@pytest.fixture
def cached_hotel_repository(hotel_repository, fake_redis):
    return CachedHotelRepository(
        repository=hotel_repository,
        redis_client=fake_redis,
    )


# --------------------------------------------------
# 8. Тестовый объект Hotel
# --------------------------------------------------

@pytest.fixture
def hotel_data():
    return {
        "name": "Test Hotel",
        "description": "Integration test hotel",
        "address": "Test Street 10",
        "city": "Berlin",
        "country": "Germany",
        "star_rating": 4,
    }


@pytest.fixture
def hotel(hotel_data):
    return Hotel(**hotel_data)


# --------------------------------------------------
# 9. FastAPI TestClient
# --------------------------------------------------

@pytest.fixture
def client(db_session, fake_redis, monkeypatch):

    # Подменяем Redis в API dependencies.
    monkeypatch.setattr(
        api_dependencies,
        "redis_client",
        fake_redis,
    )

    # Подменяем Redis в lifespan приложения.
    monkeypatch.setattr(
        main_module,
        "redis_client",
        fake_redis,
    )

    def override_get_db():
        yield db_session

    main_module.app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(main_module.app) as test_client:
            yield test_client
    finally:
        main_module.app.dependency_overrides.clear()
