import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr


class UserDomainModel(BaseModel):
    """
    Pure domain model representing a User/Account inside the security system.
    """
    id: Optional[uuid.UUID] = None
    email: EmailStr = Field(..., description="Corporate email identifier used for login credentials")
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    hashed_password: str
    role: str = Field("HR_MANAGER", pattern="^(ADMIN|HR_MANAGER)$")
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
