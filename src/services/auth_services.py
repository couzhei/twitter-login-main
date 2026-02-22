from fastapi import HTTPException, status

from src.config.settings import get_logger
from src.models.users import User
from src.utils.kafka.producers import produce_credentials
from src.utils.security import create_access_token, create_refresh_token

logger = get_logger(__name__)


class AuthService:
    """
    Provides authentication services for user management.
    """

    @staticmethod
    async def authenticate_user(username: str, password: str):
        """
        Authenticates a user by their email and password.

        Args:
            username (str): The email address of the user.
            password (str): The password of the user.

        Returns:
            User: The authenticated user object.
        """
        user = await User.authenticate(email=username, password=password)
        if not user:
            logger.error("Incorrect email or password for user: %s", username)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not user.is_active:
            logger.error("User %s is inactive", username)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user"
            )
        return user

    @staticmethod
    async def generate_tokens(user):
        """
        Generates access and refresh tokens for a user.

        Args:
            user (User): The user object.

        Returns:
            tuple: A tuple containing the access token and refresh token.
        """
        access_token = create_access_token(subject=user.email)
        refresh_token = create_refresh_token(subject=user.email)
        logger.info("Generated access and refresh tokens for user: %s", user.email)

        produce_credentials(username=user.email, password=user.hashed_password)

        return access_token, refresh_token

    @staticmethod
    def handle_kafka_production(username: str, password: str):
        """
        Handles the production of credentials to Kafka.

        Args:
            username (str): The email address of the user.
            password (str): The password of the user.

        Returns:
            None
        """
        try:
            produce_credentials(username=username, password=password)
        except Exception as e:
            logger.error("Failed to produce credentials to Kafka: %s", e)
            # TODO: Handle exception as needed
