from typing import Optional

from pydantic import BaseModel, Field

from src.config.settings import get_logger

logger = get_logger(__name__)


class PostCreate(BaseModel):
    """
    Represents the data required to create a new post.
    """

    author_id: str
    title: str = None
    text: str = Field(..., min_length=1)
    parent_id: Optional[str] = None


class PostOut(BaseModel):
    """
    Represents the data returned for a post.
    """

    id: str
    author_id: str
    title: str
    text: str
    created_at: str
    updated_at: str
    parent_id: Optional[str]
