"""Current-user identity schema."""

import uuid

from pydantic import BaseModel, EmailStr


class CurrentUserResponse(BaseModel):
    """Authenticated user identity and active company membership context."""

    id: uuid.UUID
    full_name: str
    email: EmailStr
    company_id: uuid.UUID
    company_name: str
    role: str
