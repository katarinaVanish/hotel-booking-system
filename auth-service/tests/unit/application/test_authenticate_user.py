from unittest.mock import patch

import pytest

from app.application.use_cases.authenticate_user import AuthenticateUser
from app.domain.exceptions.domain_exceptions import (
    InvalidCredentialsError,
    UserBlockedError,
)


def test_authenticate_user_success(
    user_repository,
    password_hasher,
    token_service,
    event_publisher,
    user_factory,
):
    user = user_factory(
        email="test@example.com",
        password_hash=password_hasher.hash("secret123"),
    )
    user_repository.add(user)

    use_case = AuthenticateUser(
        repository=user_repository,
        password_hasher=password_hasher,
        token_service=token_service,
        event_publisher=event_publisher,
    )

    with patch(
        "app.application.use_cases.authenticate_user.create_event"
    ) as create_event_mock:
        result = use_case.execute(
            email="test@example.com",
            password="secret123",
        )

    assert result["access_token"].startswith("token_")
    assert result["token_type"] == "bearer"

    create_event_mock.assert_called_once()
    assert len(event_publisher.published_events) == 1


def test_authenticate_user_rejects_unknown_email(
    user_repository,
    password_hasher,
    token_service,
    event_publisher,
):
    use_case = AuthenticateUser(
        user_repository,
        password_hasher,
        token_service,
        event_publisher,
    )

    with pytest.raises(InvalidCredentialsError):
        use_case.execute(
            email="unknown@example.com",
            password="secret123",
        )


def test_authenticate_user_rejects_wrong_password(
    user_repository,
    password_hasher,
    token_service,
    event_publisher,
    user_factory,
):
    user = user_factory(
        email="test@example.com",
        password_hash=password_hasher.hash("correct_password"),
    )
    user_repository.add(user)

    use_case = AuthenticateUser(
        user_repository,
        password_hasher,
        token_service,
        event_publisher,
    )

    with pytest.raises(InvalidCredentialsError):
        use_case.execute(
            email="test@example.com",
            password="wrong_password",
        )


def test_authenticate_user_rejects_blocked_user(
    user_repository,
    password_hasher,
    token_service,
    event_publisher,
    user_factory,
):
    user = user_factory(
        email="test@example.com",
        password_hash=password_hasher.hash("secret123"),
        is_blocked=True,
    )
    user_repository.add(user)

    use_case = AuthenticateUser(
        user_repository,
        password_hasher,
        token_service,
        event_publisher,
    )

    with pytest.raises(UserBlockedError):
        use_case.execute(
            email="test@example.com",
            password="secret123",
        )