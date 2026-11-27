from fastapi import APIRouter, Depends, HTTPException, status

from app.presentation.api.schemas import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse
)

from app.presentation.api.dependencies import (
    get_register_user,
    get_authenticate_user,
    get_current_user
)

from app.domain.exceptions.domain_exceptions import (
    UserAlreadyExistsError,
    InvalidCredentialsError,
    UserBlockedError
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    request: RegisterRequest,
    use_case=Depends(get_register_user)
):
    try:
        user = use_case.execute(
            email=str(request.email),
            password=request.password
        )

        return user

    except UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    request: LoginRequest,
    use_case=Depends(get_authenticate_user)
):
    try:
        return use_case.execute(
            email=str(request.email),
            password=request.password
        )

    except (InvalidCredentialsError, UserBlockedError) as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password, or account is blocked"
        ) from exc


@router.get(
    "/me",
    response_model=UserResponse
)
def get_me(
    current_user=Depends(get_current_user)
):
    return current_user