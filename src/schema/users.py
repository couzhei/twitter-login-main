from datetime import datetime
from typing import Optional, Union

from src.config.settings import get_logger

logger = get_logger(__name__)


from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., alias="password", min_length=8)


class UserDelete(BaseModel):
    """
    Represents the data required to delete a user.
    """

    email: EmailStr


class UserUpdate(BaseModel):
    """
    Represents the data required to update a user.
    """

    password: Optional[str] = Field(None, alias="password", min_length=8)
    username: Optional[str] = Field(None, title="A unique string field")


class UserOut(BaseModel):
    """
    Represents the data returned for a user.
    """

    id: str
    email: EmailStr
    created_at: str
    username: Optional[str] = Field(None, alias="username", min_length=1)
