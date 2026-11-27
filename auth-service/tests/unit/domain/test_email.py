import pytest

from app.domain.value_objects.email import Email
from app.domain.exceptions.domain_exceptions import InvalidEmailError


def test_email_is_normalized():
    email = Email("  TEST@Example.COM  ")

    assert email.value == "test@example.com"


def test_email_accepts_valid_address():
    email = Email("user@example.com")

    assert str(email) == "user@example.com"


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "invalid-email",
        "invalid",
        "@",
    ],
)
def test_email_rejects_invalid_address(value):
    with pytest.raises(InvalidEmailError):
        Email(value)


def test_email_is_immutable():
    email = Email("user@example.com")

    with pytest.raises(AttributeError):
        email.value = "other@example.com"