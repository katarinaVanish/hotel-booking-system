
import pytest

from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.value_objects.password_hash import PasswordHash
from app.domain.value_objects.user_role import UserRole

from app.domain.exceptions.domain_exceptions import (
    UserAlreadyExistsError
)


def test_add_and_get_user(repository):
    user = User(
        email=Email("customer@example.com"),
        password_hash=PasswordHash("test_hash")
    )

    repository.add(user)

    found_by_id = repository.get_by_id(user.id)
    found_by_email = repository.get_by_email(
        Email("customer@example.com")
    )

    assert found_by_id is not None
    assert found_by_id.id == user.id
    assert found_by_id.email.value == "customer@example.com"

    assert found_by_email is not None
    assert found_by_email.id == user.id


def test_get_nonexistent_user(repository):
    from uuid import uuid4

    user = repository.get_by_id(uuid4())

    assert user is None


def test_update_user(repository):
    user = User(
        email=Email("update@example.com"),
        password_hash=PasswordHash("test_hash")
    )

    repository.add(user)

    user.change_role(UserRole.HOTEL_MANAGER)
    user.block()

    repository.update(user)

    updated_user = repository.get_by_id(user.id)

    assert updated_user is not None
    assert updated_user.role == UserRole.HOTEL_MANAGER
    assert updated_user.is_blocked is True


def test_add_user_with_duplicate_email(repository):
    first_user = User(
        email=Email("duplicate@example.com"),
        password_hash=PasswordHash("hash_1")
    )

    second_user = User(
        email=Email("duplicate@example.com"),
        password_hash=PasswordHash("hash_2")
    )

    repository.add(first_user)

    with pytest.raises(UserAlreadyExistsError):
        repository.add(second_user)
