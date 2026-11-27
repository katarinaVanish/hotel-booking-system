from app.infrastructure.persistence.database import Base, engine

from app.infrastructure.persistence.room_availability_model import (
    RoomAvailabilityModel,
)

Base.metadata.create_all(bind=engine)
print("Availability Service tables created successfully.")