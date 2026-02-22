from datetime import datetime, timezone
from typing import Optional

from beanie import Document, Indexed
from pydantic import ConfigDict, Field

from src.config.settings import get_logger

logger = get_logger(__name__)

# from .users import User # In case of a 1vN relationship


class Post(Document):
    """
    Represents a post (similar to a tweet) within the application.

    Attributes:
        title (str): The title of the post.
        content (str): The content/body of the post.
        author (Link[User]): Reference to the User who authored the post.
        created_at (datetime): Timestamp of when the post was created.
        parent_id (Optional[str]): Reference to a parent post if it's a reply.
    """

    author_id: str = Field(alias="author_id")
    title: str = Field(alias="title")
    text: str = Field(...)
    created_at: str = Field(default_factory=lambda: (datetime.now(tz=timezone.utc)))
    updated_at: str = Field(default_factory=lambda: (datetime.now(tz=timezone.utc)))
    parent_id: Optional[str] = None  # Reference to Parent Post ID, if any

    model_config = ConfigDict(orm_mode=True)

    def to_dict(self):
        return {
            "id": str(self.id),
            "author_id": self.author_id,
            "title": self.title,
            "text": self.text,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "parent_id": self.parent_id,
        }

    class Settings:
        """
        Configuration for the Post document.
        """

        name = "posts"
        indexes = [
            "author",
            "created_at",
        ]

    @classmethod
    async def get_all(cls, skip: int = 0, limit: int = 10) -> list:
        """
        Retrieves all posts with pagination.

        Args:
            skip (int): The number of posts to skip.
            limit (int): The maximum number of posts to return.

        Returns:
            list: A list of posts.
        """
        posts = await cls.find().skip(skip).limit(limit).to_list()
        return posts
