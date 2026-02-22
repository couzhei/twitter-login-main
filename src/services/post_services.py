from typing import Optional

from pydantic import BaseModel


class PostCreate(BaseModel):
    """
    Schema for creating a new post.
    """

    title: str
    text: str  # Use 'text' to match the route handler
    parent_id: Optional[str] = None

    class Config:
        orm_mode = True
