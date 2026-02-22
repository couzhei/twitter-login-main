from datetime import datetime, timedelta, timezone
from typing import Any, Union

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from jwt import decode, encode

from src.config.settings import get_logger, settings

logger = get_logger(__name__)


class Password:
    """A class responsible for handling passwords."""

    # Hashing password using this instance
    ph = PasswordHasher()

    @classmethod
    def hash_password(cls, *, password: str) -> str:
        return cls.ph.hash(password)

    @classmethod
    def verify_password(cls, *, plain_password: str, hashed_password: str) -> bool:
        """
        Verifies if the provided password matches the stored hashed password.

        Args:
            plain_password (str): The plaintext password to verify.
            hashed_password (str): The stored hashed password to compare against.

        Returns:
            bool: True if the password matches, False otherwise.
        """
        try:
            return cls.ph.verify(password=plain_password, hash=hashed_password)
        except VerifyMismatchError:
            return False


def create_access_token(subject: Union[str, Any], expires_delta: int = None) -> str:
    if expires_delta is not None:
        expires_delta = datetime.now(tz=timezone.utc) + expires_delta
    else:
        expires_delta = datetime.now(tz=timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        )

    payload = {"exp": expires_delta, "sub": str(subject)}
    encoded_jwt = encode(
        payload, key=settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(subject: Union[str, Any], expires_delta: int = None) -> str:
    """
    Creates a new refresh token.
    :param subject:
    :param expires_delta:
    :return:
    """
    if expires_delta:
        expires_delta = datetime.now(tz=timezone.utc) + expires_delta
    else:
        expires_delta = datetime.now(tz=timezone.utc) + timedelta(
            minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES
        )

    payload = {"exp": expires_delta, "sub": str(subject)}
    encoded_jwt = encode(
        payload,
        algorithm=settings.JWT_ALGORITHM,
        key=settings.REFRESH_SECRET_KEY,
    )
    return encoded_jwt
