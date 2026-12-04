from fastapi import FastAPI
import logging

from contextlib import asynccontextmanager
from fastapi import FastAPI
from redis.exceptions import RedisError

from app.infrastructure.cache.redis_client import redis_client

from app.config.settings import settings
from app.presentation.api.routes.hotel_routes import router as hotel_router
from app.presentation.api.routes.room_type_routes import router as room_type_router
from app.presentation.api.routes.room_routes import router as room_router
from app.presentation.api.routes.promotion_routes import router as promotion_router
from app.presentation.api.routes.review_routes import router as review_router
from app.infrastructure.persistence.create_tables import create_tables

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    try:
        redis_client.ping()
        logger.info("Redis connection established")

    except RedisError as error:
        logger.warning(
            "Redis is unavailable. Cache is disabled: %s",
            error,
        )

    yield

    redis_client.close()
    logger.info("Redis connection closed")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Hotel Catalog Microservice",
    lifespan=lifespan,
    docs_url="/hotels/docs",
    openapi_url="/hotels/openapi.json",
)

app.include_router(hotel_router)
app.include_router(room_type_router)
app.include_router(room_router)
app.include_router(promotion_router)
app.include_router(review_router)

@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "hotel-catalog-service",
    }

