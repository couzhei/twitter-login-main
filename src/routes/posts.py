from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from src.config.settings import get_logger
from src.models.posts import Post
from src.schema.posts import PostCreate, PostOut
from src.schema.users import UserOut
from src.utils.get_auth_user import get_current_active_user

logger = get_logger(__name__)

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("/")
async def get_posts(
    skip: int = Query(0, ge=0), limit: int = Query(10, ge=1)
) -> JSONResponse:
    """
    Retrieves a list of posts.

    Args:
        skip (int): The number of posts to skip.
        limit (int): The maximum number of posts to return.

    Returns:
        JSONResponse: A JSON response containing the list of posts.
    """
    posts = await Post.get_all(skip=skip, limit=limit)
    posts = [post.to_dict() for post in posts]
    return JSONResponse(content={"posts": posts}, status_code=status.HTTP_200_OK)


@router.post("/", response_model=PostOut)
async def create_post(
    post: PostCreate,
    user: Annotated[UserOut, Depends(get_current_active_user)],
) -> PostOut:
    """
    Creates a new post.

    Args:
        post (PostCreate): The post data to create.
        user (UserOut): The currently authenticated user.

    Returns:
        PostOut: The created post.
    """
    logger.info("user %s attempts to post %s", user["id"], post)

    new_post = Post(
        author_id=str(
            user["id"]
        ),  # Assuming `author_id` is based on User email, change as needed
        title=post.title,
        text=post.text,
        parent_id=post.parent_id,
    )
    logger.info(f"user %s attempts to post:\n %s", user["id"], new_post)

    await new_post.insert()

    logger.warning('the post "%s" has been inserted', new_post.title)

    return PostOut(**new_post.to_dict())


@router.delete("/{post_id}")
async def delete_post(post_id: str) -> JSONResponse:
    """
    Deletes a post.

    Args:
        post_id (str): The ID of the post to delete.

    Returns:
        JSONResponse: A JSON response indicating the success of the deletion.
    """
    post = await Post.get(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    await post.delete()
    return JSONResponse(
        content={"detail": "Post deleted successfully"},
        status_code=status.HTTP_200_OK,
    )
