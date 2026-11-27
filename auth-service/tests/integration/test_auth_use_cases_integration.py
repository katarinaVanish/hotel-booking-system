
import pytest

from app.application.use_cases.register_user import RegisterUser
from app.application.use_cases.authenticate_user import AuthenticateUser
from app.application.use_cases.block_user import BlockUser
from app.application.use_cases.unblock_user import UnblockUser
from app.application.use_cases.change_user_role import ChangeUserRole
from app.application.use_cases.get_user import GetUser

from app.domain.value_objects.email import Email
from app.domain.value_objects.user_role import UserRole

from app.domain.exceptions.domain_exceptions import (
    UserAlreadyExistsError,
    InvalidCredentialsError,
    UserBlockedError,
    UserNotFoundError,
    InvalidUserRoleError
)


def test_register_user(
    repository,
    password_hasher,
    event_publisher
):
    use_case = RegisterUser(
        repository,
        password_hasher,
        event_publisher
    )

    user = use_case.execute(
        email="customer@example.com",
        password="StrongPassword123"
    )

    saved_user = repository.get_by_email(
        Email("customer@example.com")
    )

    assert saved_user is not None
    assert saved_user.id == user.id
    assert saved_user.role == UserRole.CUSTOMER

    # Проверяем, что пароль хранится в виде хеша.
    assert saved_user.password_hash.value != "StrongPassword123"
    assert password_hasher.verify(
        "StrongPassword123",
        saved_user.password_hash.value
    )

    # В RegisterUser публикация события сейчас закомментирована.
    assert event_publisher.events == []


def test_register_duplicate_user(
    repository,
    password_hasher,
    event_publisher
):
    use_case = RegisterUser(
        repository,
        password_hasher,
        event_publisher
    )

    use_case.execute(
        "duplicate@example.com",
        "StrongPassword123"
    )

    with pytest.raises(UserAlreadyExistsError):
        use_case.execute(
            "duplicate@example.com",
            "AnotherPassword123"
        )


def test_authenticate_user_success(
    repository,
    password_hasher,
    token_service,
    event_publisher
):
    register = RegisterUser(
        repository,
        password_hasher,
        event_publisher
    )

    user = register.execute(
        "login@example.com",
        "StrongPassword123"
    )

    authenticate = AuthenticateUser(
        repository,
        password_hasher,
        token_service,
        event_publisher
    )

    result = authenticate.execute(
        "login@example.com",
        "StrongPassword123"
    )

    assert "access_token" in result
    assert result["token_type"] == "bearer"

    payload = token_service.verify_access_token(
        result["access_token"]
    )

    assert payload["sub"] == str(user.id)
    assert payload["role"] == UserRole.CUSTOMER.value

    assert len(event_publisher.events) == 1


def test_authenticate_user_wrong_password(
    repository,
    password_hasher,
    token_service,
    event_publisher
):
    RegisterUser(
        repository,
        password_hasher,
        event_publisher
    ).execute(
        "wrong-password@example.com",
        "CorrectPassword123"
    )

    authenticate = AuthenticateUser(
        repository,
        password_hasher,
        token_service,
        event_publisher
    )

    with pytest.raises(InvalidCredentialsError):
        authenticate.execute(
            "wrong-password@example.com",
            "WrongPassword123"
        )


def test_authenticate_nonexistent_user(
    repository,
    password_hasher,
    token_service,
    event_publisher
):
    authenticate = AuthenticateUser(
        repository,
        password_hasher,
        token_service,
        event_publisher
    )

    with pytest.raises(InvalidCredentialsError):
        authenticate.execute(
            "unknown@example.com",
            "SomePassword123"
        )


def test_block_and_unblock_user(
    repository,
    password_hasher,
    event_publisher
):
    user = RegisterUser(
        repository,
        password_hasher,
        event_publisher
    ).execute(
        "block@example.com",
        "StrongPassword123"
    )

    block_use_case = BlockUser(
        repository,
        event_publisher
    )

    blocked_user = block_use_case.execute(user.id)

    assert blocked_user.is_blocked is True
    assert repository.get_by_id(user.id).is_blocked is True

    unblock_use_case = UnblockUser(
        repository,
        event_publisher
    )

    unblocked_user = unblock_use_case.execute(user.id)

    assert unblocked_user.is_blocked is False
    assert repository.get_by_id(user.id).is_blocked is False


def test_blocked_user_cannot_authenticate(
    repository,
    password_hasher,
    token_service,
    event_publisher
):
    user = RegisterUser(
        repository,
        password_hasher,
        event_publisher
    ).execute(
        "blocked@example.com",
        "StrongPassword123"
    )

    BlockUser(
        repository,
        event_publisher
    ).execute(user.id)

    authenticate = AuthenticateUser(
        repository,
        password_hasher,
        token_service,
        event_publisher
    )

    with pytest.raises(UserBlockedError):
        authenticate.execute(
            "blocked@example.com",
            "StrongPassword123"
        )


def test_change_user_role(
    repository,
    password_hasher,
    event_publisher
):
    user = RegisterUser(
        repository,
        password_hasher,
        event_publisher
    ).execute(
        "role@example.com",
        "StrongPassword123"
    )

    use_case = ChangeUserRole(
        repository,
        event_publisher
    )

    updated_user = use_case.execute(
        user.id,
        "HOTEL_MANAGER"
    )

    assert updated_user.role == UserRole.HOTEL_MANAGER

    saved_user = repository.get_by_id(user.id)

    assert saved_user.role == UserRole.HOTEL_MANAGER


def test_change_user_role_invalid_role(
    repository,
    event_publisher
):
    from uuid import uuid4

    use_case = ChangeUserRole(
        repository,
        event_publisher
    )

    with pytest.raises(InvalidUserRoleError):
        use_case.execute(
            uuid4(),
            "INVALID_ROLE"
        )


def test_get_user(
    repository,
    password_hasher,
    event_publisher
):
    user = RegisterUser(
        repository,
        password_hasher,
        event_publisher
    ).execute(
        "get-user@example.com",
        "StrongPassword123"
    )

    use_case = GetUser(repository)

    found_user = use_case.execute(user.id)

    assert found_user.id == user.id
    assert found_user.email.value == "get-user@example.com"


def test_get_nonexistent_user(repository):
    from uuid import uuid4

    use_case = GetUser(repository)

    with pytest.raises(UserNotFoundError):
        use_case.execute(uuid4())
