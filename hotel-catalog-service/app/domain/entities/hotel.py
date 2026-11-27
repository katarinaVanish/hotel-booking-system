from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass
class Hotel:
    name: str
    description: str
    address: str
    city: str
    country: str
    star_rating: int

    id: UUID = field(default_factory=uuid4)
    is_active: bool = True
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self) -> None:
        if not 1 <= self.star_rating <= 5:
            raise ValueError("Hotel star rating must be between 1 and 5")

    def update(
        self,
        name: str,
        description: str,
        address: str,
        city: str,
        country: str,
        star_rating: int,
    ) -> None:
        if not 1 <= star_rating <= 5:
            raise ValueError("Hotel star rating must be between 1 and 5")

        self.name = name
        self.description = description
        self.address = address
        self.city = city
        self.country = country
        self.star_rating = star_rating
        self.updated_at = datetime.now(timezone.utc)

    def deactivate(self) -> None:
        self.is_active = False
        self.updated_at = datetime.now(timezone.utc)

    def activate(self) -> None:
        self.is_active = True
        self.updated_at = datetime.now(timezone.utc)