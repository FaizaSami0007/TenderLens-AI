"""Authentication request and response schemas."""

import uuid

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.security import validate_password_strength
from app.schemas.user import CurrentUserResponse


class RegisterRequest(BaseModel):
    """User registration and initial company workspace creation payload."""

    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    company_name: str = Field(min_length=2, max_length=200)

    @field_validator("password")
    @classmethod
    def check_password_strength(cls, value: str) -> str:
        validate_password_strength(value)
        return value


class LoginRequest(BaseModel):
    """User login credentials payload."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RegisterResponse(BaseModel):
    """Account creation confirmation without issuing authentication credentials."""

    message: str
    user_id: uuid.UUID
    company_id: uuid.UUID
    role: str


class TokenResponse(BaseModel):
    """Access token response paired with user & active company context."""

    access_token: str
    token_type: str = "bearer"
    user_id: uuid.UUID
    company_id: uuid.UUID
    role: str
    user: CurrentUserResponse | None = None


class LogoutResponse(BaseModel):
    """Logout confirmation response."""

    message: str
