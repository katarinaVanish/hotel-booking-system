import json
import logging

from datetime import datetime
from uuid import UUID

from redis import Redis
from redis.exceptions import RedisError

from app.config.settings import settings
from app.domain.entities.hotel import Hotel
from app.domain.repositories.hotel_repository import HotelRepository


logger = logging.getLogger(__name__)


class CachedHotelRepository(HotelRepository):

    HOTELS_LIST_KEY = "hotels:all"
    HOTEL_KEY_PREFIX = "hotels:"

    def __init__(
        self,
        repository: HotelRepository,
        redis_client: Redis,
    ):
        self.repository = repository
        self.redis = redis_client
        self.ttl = settings.REDIS_CACHE_TTL

    @staticmethod
    def _serialize_hotel(hotel: Hotel) -> dict:
        return {
            "id": str(hotel.id),
            "name": hotel.name,
            "description": hotel.description,
            "address": hotel.address,
            "city": hotel.city,
            "country": hotel.country,
            "star_rating": hotel.star_rating,
            "is_active": hotel.is_active,
            "created_at": hotel.created_at.isoformat(),
            "updated_at": hotel.updated_at.isoformat(),
        }

    @staticmethod
    def _deserialize_hotel(data: dict) -> Hotel:
        return Hotel(
            id=UUID(data["id"]),
            name=data["name"],
            description=data["description"],
            address=data["address"],
            city=data["city"],
            country=data["country"],
            star_rating=data["star_rating"],
            is_active=data["is_active"],
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
        )

    def _hotel_cache_key(self, hotel_id: UUID) -> str:
        return f"{self.HOTEL_KEY_PREFIX}{hotel_id}"

    def _get_cached_hotel(self, hotel_id: UUID) -> Hotel | None:
        try:
            cached_data = self.redis.get(
                self._hotel_cache_key(hotel_id)
            )

            if cached_data is None:
                return None

            return self._deserialize_hotel(
                json.loads(cached_data)
            )

        except (RedisError, ValueError, TypeError, KeyError) as error:
            logger.warning("Redis hotel cache read failed: %s", error)
            return None

    def _cache_hotel(self, hotel: Hotel) -> None:
        try:
            self.redis.setex(
                self._hotel_cache_key(hotel.id),
                self.ttl,
                json.dumps(self._serialize_hotel(hotel)),
            )
        except RedisError as error:
            logger.warning("Redis hotel cache write failed: %s", error)

    def get_by_id(self, hotel_id: UUID) -> Hotel | None:

        cached_hotel = self._get_cached_hotel(hotel_id)

        if cached_hotel is not None:
            logger.info("Cache HIT: hotel %s", hotel_id)
            return cached_hotel

        logger.info("Cache MISS: hotel %s", hotel_id)

        hotel = self.repository.get_by_id(hotel_id)

        if hotel is not None:
            self._cache_hotel(hotel)

        return hotel

    def get_all(self) -> list[Hotel]:

        try:
            cached_data = self.redis.get(self.HOTELS_LIST_KEY)

            if cached_data is not None:
                logger.info("Cache HIT: hotels list")

                hotels_data = json.loads(cached_data)

                return [
                    self._deserialize_hotel(item)
                    for item in hotels_data
                ]

        except (RedisError, ValueError, TypeError, KeyError) as error:
            logger.warning("Redis hotels list cache read failed: %s", error)

        logger.info("Cache MISS: hotels list")

        hotels = self.repository.get_all()

        try:
            hotels_data = [
                self._serialize_hotel(hotel)
                for hotel in hotels
            ]

            self.redis.setex(
                self.HOTELS_LIST_KEY,
                self.ttl,
                json.dumps(hotels_data),
            )

        except (RedisError, TypeError, ValueError) as error:
            logger.warning("Redis hotels list cache write failed: %s", error)

        return hotels

    def add(self, hotel: Hotel) -> None:
        self.repository.add(hotel)
        self.invalidate_cache()

    def update(self, hotel: Hotel) -> bool:

        updated = self.repository.update(hotel)

        if updated:
            self.invalidate_cache(hotel.id)

        return updated

    def delete(self, hotel_id: UUID) -> bool:

        deleted = self.repository.delete(hotel_id)

        if deleted:
            self.invalidate_cache(hotel_id)

        return deleted

    def invalidate_cache(
        self,
        hotel_id: UUID | None = None,
    ) -> None:

        keys = [self.HOTELS_LIST_KEY]

        if hotel_id is not None:
            keys.append(self._hotel_cache_key(hotel_id))

        try:
            self.redis.delete(*keys)

            logger.info("Hotel cache invalidated: %s", keys)

        except RedisError as error:
            logger.warning("Redis cache invalidation failed: %s", error)