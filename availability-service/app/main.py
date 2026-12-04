from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.domain.exceptions.availability_exceptions import (
    AvailabilityError,
    ReservationNotFoundError,
    RoomNotAvailableError,
    ReservationExpiredError,
    InvalidReservationStateError,
)
from app.presentation.api.routes.availability_routes import (
    router as availability_router,
)
from app.presentation.api.routes.reservation_routes import (
    router as reservation_router,
)
from contextlib import asynccontextmanager

from app.infrastructure.persistence.create_tables import create_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield

app = FastAPI(
    title="Availability Service",
    description="Microservice for managing room availability and reservations",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/availability/docs",
    openapi_url="/availability/openapi.json",
)


@app.get("/")
def root():
    return {
        "service": "Availability Service",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
    }


@app.exception_handler(ReservationNotFoundError)
async def reservation_not_found_handler(
    request: Request,
    exc: ReservationNotFoundError,
):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )


@app.exception_handler(RoomNotAvailableError)
async def room_not_available_handler(
    request: Request,
    exc: RoomNotAvailableError,
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)},
    )


@app.exception_handler(ReservationExpiredError)
async def reservation_expired_handler(
    request: Request,
    exc: ReservationExpiredError,
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)},
    )


@app.exception_handler(InvalidReservationStateError)
async def invalid_reservation_state_handler(
    request: Request,
    exc: InvalidReservationStateError,
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)},
    )


@app.exception_handler(AvailabilityError)
async def availability_error_handler(
    request: Request,
    exc: AvailabilityError,
):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)},
    )


@app.exception_handler(IntegrityError)
async def database_conflict_handler(
    request: Request,
    exc: IntegrityError,
):
    return JSONResponse(
        status_code=409,
        content={
            "detail": "The reservation conflicts with an existing reservation."
        },
    )


app.include_router(availability_router)
app.include_router(reservation_router)