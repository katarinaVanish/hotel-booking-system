from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class DateRange:
    start_date: date
    end_date: date

    def __post_init__(self):
        if not isinstance(self.start_date, date) or isinstance(
                self.start_date, datetime
        ):
            raise ValueError("start_date must be a date")

        if not isinstance(self.end_date, date) or isinstance(
                self.end_date, datetime
        ):
            raise ValueError("end_date must be a date")

        if self.start_date >= self.end_date:
            raise ValueError(
                "start_date must be earlier than end_date"
            )

    def overlaps(self, other: "DateRange") -> bool:
        return (
            self.start_date < other.end_date
            and other.start_date < self.end_date
        )

    def contains(self, target_date: date) -> bool:
        return (
            self.start_date <= target_date < self.end_date
        )