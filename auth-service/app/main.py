import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config.settings import settings

from app.presentation.api.routes.auth_routes import router as auth_router
from app.presentation.api.routes.user_routes import router as user_router

from app.presentation.api.dependencies import (
    user_repository,
    password_hasher
)

from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.value_objects.password_hash import PasswordHash
from app.domain.value_objects.user_role import UserRole

from app.domain.exceptions.domain_exceptions import (
    DomainError
)

from app.infrastructure.persistence.database import engine
from app.infrastructure.persistence.base import Base
from app.infrastructure.persistence.user_model import UserModel

logging.basicConfig(level=logging.INFO)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Identity and Authentication Microservice"
)


app.include_router(auth_router)
app.include_router(user_router)

@app.on_event("startup")
def create_initial_admin():

    # Создаём таблицы, если их ещё нет
    Base.metadata.create_all(bind=engine)

    if not settings.BOOTSTRAP_ADMIN_EMAIL:
        return

    if not settings.BOOTSTRAP_ADMIN_PASSWORD:
        raise RuntimeError(
            "Bootstrap admin password is not configured"
        )

    email = Email(settings.BOOTSTRAP_ADMIN_EMAIL)

    existing_user = user_repository.get_by_email(email)

    if existing_user:
        logging.info("Bootstrap administrator already exists")
        return

    admin = User(
        email=email,
        password_hash=PasswordHash(
            password_hasher.hash(
                settings.BOOTSTRAP_ADMIN_PASSWORD
            )
        ),
        role=UserRole.ADMIN
    )

    user_repository.add(admin)

    logging.info("Initial administrator created")

@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "auth-service"
    }


@app.exception_handler(DomainError)
async def domain_exception_handler(
    request: Request,
    exc: DomainError
):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    )