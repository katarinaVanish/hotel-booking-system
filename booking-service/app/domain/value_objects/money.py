
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "RUB"

    def __post_init__(self):
        if not isinstance(self.amount, Decimal):
            raise ValueError("amount must be Decimal")

        if not self.amount.is_finite():
            raise ValueError("amount must be finite")

        if self.amount <= 0:
            raise ValueError("amount must be positive")

        if len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError("currency must be a three-letter code")

        object.__setattr__(self, "currency", self.currency.upper())