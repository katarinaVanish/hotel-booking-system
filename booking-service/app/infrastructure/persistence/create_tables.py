from app.infrastructure.persistence.database import Base, engine

# Импортируем модели, чтобы SQLAlchemy зарегистрировал их в metadata.
from app.infrastructure.persistence.booking_model import BookingModel
from app.infrastructure.persistence.guest_model import GuestModel
from app.infrastructure.persistence.outbox_event_model import OutboxEventModel


Base.metadata.create_all(bind=engine)
print("Booking Service tables created successfully.")