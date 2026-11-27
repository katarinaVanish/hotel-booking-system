from decimal import Decimal

import pytest

from app.domain.value_objects.money import Money


def test_money_creation():
    money = Money(Decimal("1000.50"))

    assert money.amount == Decimal("1000.50")
    assert money.currency == "RUB"


def test_money_custom_currency():
    money = Money(
        amount=Decimal("100"),
        currency="usd",
    )

    assert money.currency == "USD"


@pytest.mark.parametrize(
    "amount",
    [
        Decimal("0"),
        Decimal("-100"),
    ],
)
def test_money_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError, match="amount must be positive"):
        Money(amount)


@pytest.mark.parametrize(
    "amount",
    [
        100,
        100.50,
        "100",
    ],
)
def test_money_requires_decimal(amount):
    with pytest.raises(ValueError, match="amount must be Decimal"):
        Money(amount)


@pytest.mark.parametrize(
    "amount",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_money_rejects_non_finite_amount(amount):
    with pytest.raises(ValueError, match="amount must be finite"):
        Money(amount)


@pytest.mark.parametrize(
    "currency",
    [
        "RU",
        "RUBB",
        "12A",
        "",
    ],
)
def test_money_rejects_invalid_currency(currency):
    with pytest.raises(ValueError, match="currency must be a three-letter code"):
        Money(
            amount=Decimal("100"),
            currency=currency,
        )


def test_money_is_immutable():
    money = Money(Decimal("100"))

    with pytest.raises(AttributeError):
        money.amount = Decimal("200")