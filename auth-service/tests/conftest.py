import pytest
from uuid import uuid4

from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.value_objects.password_hash import PasswordHash
from app.domain.value_objects.user_role import UserRole


class FakeUserRepository:
    def __init__(self):
        self.users = {}

    def add(self, user: User):
        self.users[user.email.value] = user

    def get_by_email(self, email: Email):
        return self.users.get(email.value)

    def get_by_id(self, user_id):
        for user in self.users.values():
            if user.id == user_id:
                return user
        return None

    def update(self, user: User):
        self.users[user.email.value] = user


class FakePasswordHasher:
    def hash(self, password: str) -> str:
        return f"hashed_{password}"

    def verify(self, password: str, password_hash: str) -> bool:
        return password_hash == f"hashed_{password}"


class FakeTokenService:
    def create_access_token(self, user_id, role: str) -> str:
        return f"token_{user_id}_{role}"


class FakeEventPublisher:
    def __init__(self):
        self.published_events = []

    def publish(self, event):
        self.published_events.append(event)


@pytest.fixture
def user_repository():
    return FakeUserRepository()


@pytest.fixture
def password_hasher():
    return FakePasswordHasher()


@pytest.fixture
def token_service():
    return FakeTokenService()


@pytest.fixture
def event_publisher():
    return FakeEventPublisher()


@pytest.fixture
def user_factory():
    def create_user(
        email="test@example.com",
        password_hash="hashed_password",
        role=UserRole.CUSTOMER,
        is_blocked=False,
    ):
        return User(
            email=Email(email),
            password_hash=PasswordHash(password_hash),
            role=role,
            id=uuid4(),
            is_blocked=is_blocked,
        )

    return create_user