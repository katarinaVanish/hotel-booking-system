from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.persistence.outbox_event_model import (
    OutboxEventModel,
)


class OutboxRepository:

    def __init__(self, session: Session):
        self.session = session

    def add(
        self,
        event_id: UUID,
        event_type: str,
        aggregate_type: str,
        aggregate_id: UUID,
        payload: dict,
    ) -> None:
        event = OutboxEventModel(
            event_id=event_id,
            event_type=event_type,
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            payload=payload,
        )

        self.session.add(event)

    def get_unpublished(
        self,
        limit: int = 100,
    ) -> list[OutboxEventModel]:

        stmt = (
            select(OutboxEventModel)
            .where(
                OutboxEventModel.published_at.is_(None)
            )
            .order_by(
                OutboxEventModel.created_at
            )
            .limit(limit)
            .with_for_update(skip_locked=True)
        )

        return list(
            self.session.execute(stmt).scalars().all()
        )

    def mark_as_published(
        self,
        event_id: UUID,
    ) -> None:

        event = self.session.get(
            OutboxEventModel,
            event_id,
        )

        if event is None:
            return

        event.published_at = datetime.now(timezone.utc)