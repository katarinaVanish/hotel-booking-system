import json
import logging

from uuid import UUID

from redis import Redis
from redis.exceptions import RedisError

from app.config.settings import settings
from app.domain.entities.room_type import RoomType
from app.domain.repositories.room_type_repository import RoomTypeRepository


logger = logging.getLogger(__name__)


class CachedRoomTypeRepository(RoomTypeRepository):

    LIST_KEY = "room_types:all"
    KEY_PREFIX = "room_types:"

    def __init__(
        self,
        repository: RoomTypeRepository,
        redis_client: Redis,
    ):
        self.repository = repository
        self.redis = redis_client
        self.ttl = settings.REDIS_CACHE_TTL

    @staticmethod
    def _serialize(room_type: RoomType) -> dict:
        return {
            "id": str(room_type.id),
            "name": room_type.name,
            "description": room_type.description,
            "max_guests": room_type.max_guests,
        }

    @staticmethod
    def _deserialize(data: dict) -> RoomType:
        return RoomType(
            id=UUID(data["id"]),
            name=data["name"],
            description=data["description"],
            max_guests=data["max_guests"],
        )

    def _item_key(self, room_type_id: UUID) -> str:
        return f"{self.KEY_PREFIX}{room_type_id}"

    def get_by_id(self, room_type_id: UUID) -> RoomType | None:
        try:
            cached = self.redis.get(self._item_key(room_type_id))

            if cached is not None:
                logger.info("Cache HIT: room type %s", room_type_id)
                return self._deserialize(json.loads(cached))

        except (RedisError, ValueError, TypeError, KeyError) as error:
            logger.warning("Room type cache read failed: %s", error)

        logger.info("Cache MISS: room type %s", room_type_id)

        room_type = self.repository.get_by_id(room_type_id)

        if room_type is not None:
            try:
                self.redis.setex(
                    self._item_key(room_type_id),
                    self.ttl,
                    json.dumps(self._serialize(room_type)),
                )
            except RedisError as error:
                logger.warning("Room type cache write failed: %s", error)

        return room_type

    def get_all(self) -> list[RoomType]:
        try:
            cached = self.redis.get(self.LIST_KEY)

            if cached is not None:
                logger.info("Cache HIT: room types list")
                return [
                    self._deserialize(item)
                    for item in json.loads(cached)
                ]

        except (RedisError, ValueError, TypeError, KeyError) as error:
            logger.warning("Room types list cache read failed: %s", error)

        logger.info("Cache MISS: room types list")

        room_types = self.repository.get_all()

        try:
            data = [
                self._serialize(room_type)
                for room_type in room_types
            ]

            self.redis.setex(
                self.LIST_KEY,
                self.ttl,
                json.dumps(data),
            )

        except (RedisError, TypeError, ValueError) as error:
            logger.warning("Room types list cache write failed: %s", error)

        return room_types

    def add(self, room_type: RoomType) -> None:
        self.repository.add(room_type)
        self.invalidate_cache(room_type.id)

    def update(self, room_type: RoomType) -> bool:
        updated = self.repository.update(room_type)

        if updated:
            self.invalidate_cache(room_type.id)

        return updated

    def invalidate_cache(self, room_type_id: UUID | None = None) -> None:
        keys = [self.LIST_KEY]

        if room_type_id is not None:
            keys.append(self._item_key(room_type_id))

        try:
            self.redis.delete(*keys)
            logger.info("Room type cache invalidated: %s", keys)

        except RedisError as error:
            logger.warning("Room type cache invalidation failed: %s", error)