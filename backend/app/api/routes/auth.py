"""Authentication endpoints: register, login, logout, and current-user identity."""

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.db.session import get_db
from app.schemas.auth import (
    LoginRequest,
    LogoutResponse,
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
)
from app.schemas.user import CurrentUserResponse
from app.services.auth_service import (
    authenticate_user,
    refresh_user_session,
    register_user_and_company,
    revoke_user_tokens,
)

router = APIRouter()
_REFRESH_COOKIE_NAME = "tl_refresh_token"


def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    settings = get_settings()
    is_prod = settings.APP_ENV == "production"
    response.set_cookie(
        key=_REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=is_prod,
        samesite="none" if is_prod else "lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path=f"{settings.API_V1_PREFIX}/auth",
    )


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
) -> RegisterResponse:
    """Register a new user and initial company workspace without issuing auth tokens."""
    user, company, membership = register_user_and_company(db, payload)
    return RegisterResponse(
        message="Your workspace has been created. Please sign in to continue.",
        user_id=user.id,
        company_id=company.id,
        role=membership.role,
    )


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Authenticate an active user and return access token + HttpOnly refresh cookie."""
    user, membership, access_token, refresh_token = authenticate_user(db, payload)
    _set_refresh_cookie(response, refresh_token)
    return TokenResponse(
        access_token=access_token,
        user_id=user.id,
        company_id=membership.company_id,
        role=membership.role,
    )


@router.get("/me", response_model=CurrentUserResponse)
def read_current_user(auth: AuthContext = Depends(get_current_auth)) -> CurrentUserResponse:
    """Return the authenticated user's profile and active company context."""
    return CurrentUserResponse(
        id=auth.user.id,
        full_name=auth.user.full_name,
        email=auth.user.email,
        company_id=auth.company.id,
        company_name=auth.company.name,
        role=auth.role,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_session(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Rotate refresh cookie and issue a fresh access token with origin CSRF check."""
    settings = get_settings()
    origin = request.headers.get("origin")
    if settings.APP_ENV == "production" and origin and origin not in settings.cors_origins:
        raise AppError(
            status_code=status.HTTP_403_FORBIDDEN,
            code="CSRF_ORIGIN_MISMATCH",
            message="Cross-origin refresh request rejected.",
        )
    raw_refresh = request.cookies.get(_REFRESH_COOKIE_NAME)
    user, membership, access_token, new_refresh_token = refresh_user_session(
        db, raw_refresh
    )
    _set_refresh_cookie(response, new_refresh_token)
    return TokenResponse(
        access_token=access_token,
        user_id=user.id,
        company_id=membership.company_id,
        role=membership.role,
    )


@router.post("/logout", response_model=LogoutResponse)
def logout(
    response: Response,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> LogoutResponse:
    """Revoke active tokens for the user and clear the refresh cookie."""
    settings = get_settings()
    is_prod = settings.APP_ENV == "production"
    revoke_user_tokens(db, auth.user)
    response.delete_cookie(
        key=_REFRESH_COOKIE_NAME,
        path=f"{settings.API_V1_PREFIX}/auth",
        httponly=True,
        secure=is_prod,
        samesite="none" if is_prod else "lax",
    )
    return LogoutResponse(message="Successfully logged out.")
