from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.schemas.auth import UserRegister, UserLogin, UserProfile
from app.services.auth_service import auth_service
from app.auth.dependencies import get_current_user
from app.utils.response import success_response, error_response

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user_in: UserRegister):
    """Register a new user (Member 2 backend functionality)."""

    try:
        result = await auth_service.register_user(user_in)

        return success_response(
            data=result,
            message="User registered successfully",
            status_code=201,
        )

    except ValueError as e:

        return error_response(
            message=str(e),
            status_code=400
        )


@router.post("/login")
async def login(credentials: UserLogin):
    """Authenticate user and return JWT access token."""

    try:

        result = await auth_service.login_user(
            credentials
        )

        return success_response(
            data=result,
            message="Login successful",
        )

    except ValueError as e:

        return error_response(
            message=str(e),
            status_code=401
        )


@router.post("/token")
async def token(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    """
    OAuth2-compatible login endpoint used by Swagger UI.
    """

    credentials = UserLogin(
        email=form_data.username,
        password=form_data.password
    )

    try:

        result = await auth_service.login_user(
            credentials
        )

        return {
            "access_token": result["token"]["access_token"],
            "token_type": "bearer"
        }

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


@router.get("/profile")
async def get_profile(
    current_user: dict = Depends(get_current_user)
):
    """Retrieve current authenticated user profile."""

    return success_response(
        data=current_user,
        message="Profile retrieved successfully",
    )