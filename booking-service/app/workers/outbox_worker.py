import logging
import time

from app.infrastructure.persistence.database import SessionLocal
from app.infrastructure.messaging.rabbitmq_publisher import (
    RabbitMQPublisher,
)
from app.infrastructure.persistence.repositories.outbox_repository import (
    OutboxRepository,
)


logging.basicConfig(
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


POLL_INTERVAL = 2


def process_outbox() -> None:

    db = SessionLocal()

    try:
        repository = OutboxRepository(db)
        publisher = RabbitMQPublisher()

        events = repository.get_unpublished(
            limit=100
        )

        if not events:
            return

        for event in events:

            try:
                publisher.publish(
                    event_type=event.event_type,
                    payload=event.payload,
                )

                repository.mark_as_published(
                    event.event_id
                )

                db.commit()

                logger.info(
                    "Outbox event published: %s",
                    event.event_id,
                )

            except Exception:
                db.rollback()

                logger.exception(
                    "Failed to publish outbox event: %s",
                    event.event_id,
                )

    finally:
        db.close()


def main() -> None:

    logger.info(
        "Outbox worker started"
    )

    while True:

        try:
            process_outbox()

        except Exception:
            logger.exception(
                "Outbox worker error"
            )

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    main()