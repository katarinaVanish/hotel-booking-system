import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.presentation.api.routes.notification_routes import (
    router as notification_router,
)

from app.domain.exceptions.notification_exceptions import (
    NotificationNotFoundError,
    InvalidNotificationStateError,
    NotificationDeliveryError,
)
from contextlib import asynccontextmanager

from app.infrastructure.persistence.create_tables import create_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


app = FastAPI(
    title="Hotel Notification Service",
    description="Microservice for sending and managing notifications",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/notifications/docs",
    openapi_url="/notifications/openapi.json",
)


app.include_router(notification_router)


@app.exception_handler(NotificationNotFoundError)
async def notification_not_found_handler(
    request: Request,
    exc: NotificationNotFoundError,
):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )


@app.exception_handler(InvalidNotificationStateError)
async def invalid_notification_state_handler(
    request: Request,
    exc: InvalidNotificationStateError,
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)},
    )


@app.exception_handler(NotificationDeliveryError)
async def notification_delivery_error_handler(
    request: Request,
    exc: NotificationDeliveryError,
):
    return JSONResponse(
        status_code=502,
        content={"detail": str(exc)},
    )


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "service": "notification-service",
        "status": "healthy",
    }

@app.get("/")
def root():
    return {
        "service": "Notification Service",
        "description": "Микросервис управления уведомлениями",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs",
        "health": "/health"
    }