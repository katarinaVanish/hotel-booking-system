
from app.infrastructure.persistence.database import Base, engine

from app.infrastructure.persistence.notification_model import (
    NotificationModel,
)


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)
    print("Notification Service tables created successfully.")
