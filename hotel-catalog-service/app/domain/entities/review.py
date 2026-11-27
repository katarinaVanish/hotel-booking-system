from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass
class Review:
    hotel_id: UUID
    author_id: UUID
    rating: int
    comment: str

    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def edit(self, rating: int, comment: str) -> None:
        self.rating = rating
        self.comment = comment
        self.updated_at = datetime.now(timezone.utc)