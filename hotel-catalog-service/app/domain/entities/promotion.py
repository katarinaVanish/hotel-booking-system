from dataclasses import dataclass, field
from datetime import date
from uuid import UUID, uuid4


@dataclass
class Promotion:
    hotel_id: UUID
    name: str
    description: str
    discount_percent: float
    start_date: date
    end_date: date

    id: UUID = field(default_factory=uuid4)
    is_active: bool = False

    def activate(self) -> None:
        self.is_active = True

    def deactivate(self) -> None:
        self.is_active = False