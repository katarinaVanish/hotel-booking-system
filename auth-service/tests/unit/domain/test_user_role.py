import pytest

from app.domain.value_objects.user_role import UserRole


def test_user_role_contains_expected_values():
    assert UserRole.CUSTOMER.value == "CUSTOMER"
    assert UserRole.HOTEL_MANAGER.value == "HOTEL_MANAGER"
    assert UserRole.ADMIN.value == "ADMIN"


@pytest.mark.parametrize(
    "role",
    [
        UserRole.CUSTOMER,
        UserRole.HOTEL_MANAGER,
        UserRole.ADMIN,
    ],
)
def test_user_role_is_string_enum(role):
    assert isinstance(role, str)