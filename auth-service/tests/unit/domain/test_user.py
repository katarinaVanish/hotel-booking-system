import pytest

from app.domain.value_objects.user_role import UserRole
from app.domain.exceptions.domain_exceptions import UserBlockedError


def test_user_is_created_with_default_values(user_factory):
    user = user_factory()

    assert user.email.value == "test@example.com"
    assert user.password_hash.value == "hashed_password"
    assert user.role == UserRole.CUSTOMER
    assert user.is_blocked is False
    assert user.id is not None
    assert user.created_at is not None


def test_user_can_be_blocked(user_factory):
    user = user_factory()

    user.block()

    assert user.is_blocked is True


def test_user_can_be_unblocked(user_factory):
    user = user_factory(is_blocked=True)

    user.unblock()

    assert user.is_blocked is False


def test_user_can_change_role(user_factory):
    user = user_factory()

    user.change_role(UserRole.HOTEL_MANAGER)

    assert user.role == UserRole.HOTEL_MANAGER


def test_blocked_user_cannot_pass_ensure_not_blocked(user_factory):
    user = user_factory(is_blocked=True)

    with pytest.raises(UserBlockedError):
        user.ensure_not_blocked()


def test_active_user_passes_ensure_not_blocked(user_factory):
    user = user_factory()

    user.ensure_not_blocked()