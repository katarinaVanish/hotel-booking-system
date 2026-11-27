
from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class StayPeriod:
    check_in: date
    check_out: date

    def __post_init__(self):
        if (
            not isinstance(self.check_in, date)
            or isinstance(self.check_in, datetime)
        ):
            raise ValueError("check_in must be a date")

        if (
            not isinstance(self.check_out, date)
            or isinstance(self.check_out, datetime)
        ):
            raise ValueError("check_out must be a date")

        if self.check_in >= self.check_out:
            raise ValueError("check_in must be earlier than check_out")

        if self.check_in < date.today():
            raise ValueError("check_in cannot be in the past")

    @property
    def nights(self) -> int:
        return (self.check_out - self.check_in).days