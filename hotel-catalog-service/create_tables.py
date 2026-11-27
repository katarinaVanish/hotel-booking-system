from app.infrastructure.persistence.base import Base
from app.infrastructure.persistence.database import engine

from app.infrastructure.persistence.hotel_model import HotelModel
from app.infrastructure.persistence.room_type_model import RoomTypeModel
from app.infrastructure.persistence.room_model import RoomModel
from app.infrastructure.persistence.promotion_model import PromotionModel
from app.infrastructure.persistence.review_model import ReviewModel


Base.metadata.create_all(bind=engine)

print("Таблицы успешно созданы!")
print(f"База данных: {engine.url.database}")
