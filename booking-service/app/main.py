from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.presentation.api.routes.booking_routes import router as booking_router

from app.domain.exceptions.booking_exceptions import (
    BookingNotFoundError,
    InvalidBookingStateError,
)

from contextlib import asynccontextmanager

from app.infrastructure.persistence.create_tables import create_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="Hotel Booking Service",
    description="Microservice for hotel room bookings",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/bookings/docs",
    openapi_url="/bookings/openapi.json",
)


app.include_router(booking_router)


@app.exception_handler(BookingNotFoundError)
async def booking_not_found_handler(
    request: Request,
    exc: BookingNotFoundError,
):
    return JSONResponse(
        status_code=404,
        content={
            "detail": str(exc),
        },
    )


@app.exception_handler(InvalidBookingStateError)
async def invalid_booking_state_handler(
    request: Request,
    exc: InvalidBookingStateError,
):
    return JSONResponse(
        status_code=409,
        content={
            "detail": str(exc),
        },
    )


@app.exception_handler(RuntimeError)
async def integration_error_handler(
    request: Request,
    exc: RuntimeError,
):
    return JSONResponse(
        status_code=502,
        content={
            "detail": str(exc),
        },
    )


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "service": "booking-service",
        "status": "healthy",
    }