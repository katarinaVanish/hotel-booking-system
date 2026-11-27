from unittest.mock import patch

import pytest

from app.application.use_cases.register_user import RegisterUser
from app.domain.value_objects.user_role import UserRole
from app.domain.exceptions.domain_exceptions import UserAlreadyExistsError


def test_register_user_success(
    user_repository,
    password_hasher,
    event_publisher,
):
    use_case = RegisterUser(
        repository=user_repository,
        password_hasher=password_hasher,
        event_publisher=event_publisher,
    )

    with patch(
        "app.application.use_cases.register_user.create_event"
    ):
        user = use_case.execute(
            email="test@example.com",
            password="secret123",
        )

    assert user.email.value == "test@example.com"
    assert user.password_hash.value == "hashed_secret123"
    assert user.role == UserRole.CUSTOMER
    assert user.is_blocked is False

    saved_user = user_repository.get_by_email(user.email)

    assert saved_user is user


def test_register_user_hashes_password(
    user_repository,
    password_hasher,
    event_publisher,
):
    use_case = RegisterUser(
        user_repository,
        password_hasher,
        event_publisher,
    )

    with patch(
        "app.application.use_cases.register_user.create_event"
    ):
        user = use_case.execute(
            email="test@example.com",
            password="my_password",
        )

    assert user.password_hash.value != "my_password"
    assert user.password_hash.value == password_hasher.hash("my_password")


def test_register_user_rejects_existing_email(
    user_repository,
    password_hasher,
    event_publisher,
    user_factory,
):
    existing_user = user_factory(email="test@example.com")
    user_repository.add(existing_user)

    use_case = RegisterUser(
        user_repository,
        password_hasher,
        event_publisher,
    )

    with pytest.raises(UserAlreadyExistsError):
        use_case.execute(
            email="test@example.com",
            password="another_password",
        )