from typing import Annotated
from jwt import decode, PyJWTError
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime
from fastapi import HTTPException, status

from src.models import User
from src.schema.users import UserOut
from src.config.settings import settings
from src.config.settings import get_logger

logger = get_logger(__name__)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="reception/access-token",
    # scheme_name="JWT",
)


async def get_current_user(token: str):
    logger.info("Getting the user from the given token...")
    try:
        payload = decode(
            token, key=settings.JWT_SECRET_KEY, algorithms=settings.JWT_ALGORITHM
        )
        email, exp = payload.get("sub"), payload.get("exp")
        if email is None:
            return None
        # TOKEN EXPIRATION CHECK
        if datetime.fromtimestamp(exp) < datetime.now():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user = await User.get_by_email(email=email)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Could not find user",
            )
        return user
    except (ValueError, PyJWTError) as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"{e}",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_active_user(
    token: Annotated[str, Depends(oauth2_scheme)]
) -> UserOut:
    user = await get_current_user(token=token)
    if not user:
        return None

    return user.to_dict()  # .to_dict()
    # TODO: Should I consider using UserOut which is a schema of the user instance
    # return UserOut(email=user.email, created_at=str(user.created_at))
