
from app.infrastructure.persistence.base import Base
from app.infrastructure.persistence.database import engine

# Импортируем все модели, чтобы SQLAlchemy зарегистрировал таблицы.
from app.infrastructure.persistence.hotel_model import HotelModel
from app.infrastructure.persistence.room_type_model import RoomTypeModel
from app.infrastructure.persistence.room_model import RoomModel
from app.infrastructure.persistence.promotion_model import PromotionModel
from app.infrastructure.persistence.review_model import ReviewModel


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)
    print("Hotel Catalog Service tables created successfully.")
