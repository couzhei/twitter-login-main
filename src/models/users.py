from datetime import datetime, timezone
from typing import Annotated, Optional, Union

from beanie import Document, Indexed
from pydantic import EmailStr, Field

from src.config.settings import get_logger
from src.utils.security import Password

logger = get_logger(__name__)


class User(Document):
    """
    Represents a user within the application.

    Attributes:
        email (EmailStr): The user's unique email address.
        hashed_password (str): The hashed version of the user's password.
        is_active (bool): Indicates whether the user's account is active.
        created_at (datetime): Timestamp of when the user was created.
        refresh_token (Optional[str]): The JWT refresh token associated with the user.
    """

    email: Annotated[EmailStr, Indexed(unique=True)]
    username: Optional[str] = Field(default=None, alias="Username")
    # or ?
    # username: Annotated[Union[str, None], Indexed(unique=True)] = None
    hashed_password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)

    class Settings:
        """
        Configuration for the User document.
        """

        name = "users"
        indexes = [
            "email",
        ]

    def to_dict(self):
        """
        Converts the User object to a dictionary.

        Returns:
            dict: A dictionary representation of the User object.
        """
        return {
            "id": str(self.id),
            "email": self.email,
            "username": self.username,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "is_active": self.is_active,
            "is_superuser": self.is_superuser,
        }

    @classmethod
    async def get_all_paginated(cls, skip: int = 0, limit: int = 10) -> dict:
        """
        Retrieves all users with pagination.

        Args:
            skip (int): The number of users to skip.
            limit (int): The maximum number of users to return.

        Returns:
            dict: A dictionary containing the users, pagination details, and total count.
        """
        users = await cls.find().skip(skip).limit(limit).to_list()
        return {
            "users": [user.to_dict() for user in users],
            "skip": skip,
            "limit": limit,
            "total": len(users),
        }

    @classmethod
    async def get_by_email(cls, email: str) -> Optional["User"]:
        """
        Retrieves a user by their email address.

        Args:
            email (str): The email address of the user to retrieve.

        Returns:
            Optional[User]: The user object if found, or None if not found.
        """
        return await cls.find_one(cls.email == email)

    @classmethod
    async def authenticate(cls, email: str, password: str) -> Optional["User"]:
        """
        Authenticates a user by their email and password.

        Args:
            email (str): The email address of the user.
            password (str): The password of the user.

        Returns:
            Optional[User]: The user object if authenticated, or None if not authenticated.
        """
        user = await cls.get_by_email(email=email)
        # why not
        # user = cls.get_by_email(... (why is there a need for await there?)
        if not user or not Password.verify_password(
            plain_password=password, hashed_password=str(user.hashed_password)
        ):
            return None
        return user

    # class Settings:
    #     collection = "users"  # MongoDB collection name
    #     indexes = [
    #         {
    #             "fields": ["username", "email"],
    #             "unique": True,
    #         }
    #     ]
