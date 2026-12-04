import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.presentation.api.routes.payment_routes import router as payment_router

from app.domain.exceptions.payment_exceptions import (
    PaymentNotFoundError,
    InvalidPaymentStateError,
    PaymentAlreadyExistsError,
    PaymentProviderError,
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
    title="Hotel Payment Service",
    description="Microservice for processing payments and refunds",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/payments/docs",
    openapi_url="/payments/openapi.json",
)


app.include_router(payment_router)


@app.exception_handler(PaymentNotFoundError)
async def payment_not_found_handler(
    request: Request,
    exc: PaymentNotFoundError,
):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )


@app.exception_handler(InvalidPaymentStateError)
async def invalid_payment_state_handler(
    request: Request,
    exc: InvalidPaymentStateError,
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)},
    )


@app.exception_handler(PaymentAlreadyExistsError)
async def payment_already_exists_handler(
    request: Request,
    exc: PaymentAlreadyExistsError,
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)},
    )


@app.exception_handler(PaymentProviderError)
async def payment_provider_error_handler(
    request: Request,
    exc: PaymentProviderError,
):
    return JSONResponse(
        status_code=502,
        content={"detail": str(exc)},
    )


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "service": "payment-service",
        "status": "healthy",
    }