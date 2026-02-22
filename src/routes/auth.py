from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm

from src.config.settings import get_logger
from src.models.users import User
from src.schema.users import UserCreate, UserOut
from src.services.auth_services import AuthService
from src.utils.get_auth_user import get_current_active_user

logger = get_logger(__name__)

router = APIRouter(prefix="/reception", tags=["authentication"])


#########################################
#     SIGNUP AND USER AUTHENTICATION    #
#########################################
@router.get("/me", response_model=UserOut)
async def get_current_user(
    current_user: Annotated[User, Depends(get_current_active_user)]
) -> UserOut:
    """
    Retrieves the current authenticated user's information.

    Args:
        current_user (User): The currently authenticated user.

    Returns:
        UserOut: The user's information.
    """
    return UserOut(**current_user).model_dump()


@router.post("/access-token")  # response_model=?
async def get_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> dict:
    """
    Generates access and refresh tokens for authenticated users.

    Args:
        form_data (OAuth2PasswordRequestForm): Form data containing username and password.

    Raises:
        HTTPException: If authentication fails.

    Returns:
        Token: An object containing the access and refresh tokens.
    """
    logger.info("Received request for access token")
    user = await AuthService.authenticate_user(
        username=form_data.username, password=form_data.password
    )
    if not user:
        logger.error(
            "Incorrect email or password for user: %s",
            form_data.username,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        logger.error("User %s is inactive", form_data.username)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user"
        )

    access_token, refresh_token = await AuthService.generate_tokens(user)

    logger.info("Generated access and refresh tokens for user: %s", user.email)

    # Handle the exception as needed, e.g., continue without failing the request
    return {"access_token": access_token, "refresh_token": refresh_token}


@router.post("/register")  # , response_model=UserOut)
async def register_user(user: UserCreate) -> JSONResponse:
    """
    Registers a new user in the system.

    Args:
        user (UserCreate): The user data to register.

    Returns:
        JSONResponse: A JSON response indicating the success of the registration.
    """
    # existing_user = await User.query.where(User.email == user.email).gino.first()
    logger.info(
        "Received request to register user with email: %s",
        user.email,
    )
    existing_user = await User.find_one(User.email == user.email)
    if existing_user:
        logger.error("Registration failed: Email %s already registered", user.email)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    user.password = Password.hash_password(password=user.password)
    user = await User(email=user.email, hashed_password=user.password).insert()
    logger.info("User %s registered successfully", user.email)
    return JSONResponse(
        content=UserOut(**user.to_dict()).model_dump(),
        status_code=status.HTTP_201_CREATED,
    )
