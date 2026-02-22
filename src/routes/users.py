from datetime import datetime, timezone
from typing import Annotated

from beanie.exceptions import DocumentNotFound
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from src.config.settings import get_logger
from src.models.users import User
from src.schema.users import UserOut, UserUpdate
from src.utils.get_auth_user import get_current_active_user
from src.utils.security import Password

logger = get_logger(__name__)

router = APIRouter(prefix="/users", tags=["users"])


#########################################
# USERS CRUD OPERATIONS /user/{user_id} #
#########################################


@router.get("/")
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1),
) -> JSONResponse:
    """
    Retrieves a list of users.

    Args:
        skip (int): The number of users to skip.
        limit (int): The maximum number of users to return.

    Returns:
        JSONResponse: A JSON response containing the list of users.
    """
    logger.info("Fetching all users with skip=%d and limit=%d", skip, limit)
    users = await User.get_all_paginated(skip=skip, limit=limit)
    logger.info("Fetched %d users", len(users))
    return JSONResponse(
        content={
            "message": "Successfully attained users.",
            "data": users,
        },
        status_code=status.HTTP_200_OK,
    )


@router.get("/{user_id}", summary="Details of a user with an specific ID")
async def user_details(
    user_id: str,
    current_user: UserOut = Depends(get_current_active_user),
):
    """
    Retrieves details of a user with a specific ID.

    Args:
        user_id (str): The ID of the user to retrieve details for.
        current_user (UserOut): The currently authenticated user.

    Returns:
        JSONResponse: A JSON response containing the user details.
    """
    logger.info(
        "User %s attempts to look up user with ID %s",
        current_user.get("email"),
        user_id,
    )
    requested_user = await User.get(user_id)
    if not requested_user:
        logger.error("User with ID %s not found", user_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return JSONResponse(
        content=requested_user.to_dict(), status_code=status.HTTP_200_OK
    )


@router.put("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: str,
    user_update: UserUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> JSONResponse:
    """
    Updates a user's information.

    Args:
        user_id (str): The ID of the user to update.
        user_update (UserUpdate): The updated user data.
        current_user (UserOut): The currently authenticated user.

    Returns:
        JSONResponse: A JSON response indicating the success of the update.
    """
    logger.info(
        "User %s attempts to update user with ID %s",
        current_user.get("email"),
        user_id,
    )
    user = await User.get(user_id)
    if not user:
        logger.error("User with ID %s not found", user_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if current_user.get("id") != user_id:
        logger.error(
            "User %s attempted to edit user with ID %s",
            current_user.get("email"),
            user_id,
        )
        raise HTTPException(
            status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
            detail="You're not allowed to edit this user.",
        )
    # TODO: these should violate both functional and OO design of the application
    # Hardcoded update
    user.username = user_update.username or user.username
    user.hashed_password = (
        Password.hash_password(password=user_update.password)
        if user_update.password
        else user.hashed_password
    )
    user.updated_at = datetime.now(tz=timezone.utc)
    try:
        await user.replace()
    except (ValueError, DocumentNotFound):
        print("Can't replace a non existing document")

    logger.info("User %s updated themselves successfully", user_id)
    return JSONResponse(
        content={
            "message": "The user has been updated successfully",
            "data": user.to_dict(),
        },
        status_code=status.HTTP_200_OK,
    )


@router.delete("/{user_id}", response_model=dict)
async def delete_user(
    user_id: str,
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> JSONResponse:
    """
    Deletes a user.

    Args:
        user_id (str): The ID of the user to delete.
        current_user (UserOut): The currently authenticated user.

    Returns:
        JSONResponse: A JSON response indicating the success of the deletion.
    """
    logger.info(
        "User %s attempts to delete user with ID %s",
        current_user.get("email"),
        user_id,
    )
    if user_id != current_user.get("id"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to delete this user.",
        )
    user = await User.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    await user.delete()
    logger.info("User %s deleted successfully", user_id)
    return JSONResponse(
        content={"detail": "User deleted successfully"},
        status_code=status.HTTP_200_OK,
    )
