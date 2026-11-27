from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class CancellationInfo:
    reason: str
    cancelled_at: datetime
    refund_id: UUID | None = None

    def __post_init__(self):
        if not self.reason.strip():
            raise ValueError("Cancellation reason cannot be empty")

        if self.cancelled_at.tzinfo is None:
            raise ValueError("cancelled_at must be timezone-aware")