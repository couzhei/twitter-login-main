import logging
import logging.config
import sys
from typing import Optional

from pydantic_settings import BaseSettings


def get_logger(name):
    logger = logging.getLogger(name=name)
    logger.setLevel(logging.DEBUG)

    # StreamHandler for the console
    stream_handler = logging.StreamHandler(sys.stdout)
    log_formatter = logging.Formatter(
        "%(asctime)s [%(processName)s: %(process)d] [%(threadName)s: %(thread)d] [%(levelname)s] %(name)s: %(message)s"
    )
    stream_handler.setFormatter(log_formatter)
    logger.addHandler(stream_handler)
    return logger


# import coloredlogs


class Settings(BaseSettings):
    """
    Configuration settings for the application.

    Attributes:
        MONGODB_HOST (str): Host address for MongoDB.
        MONGODB_PORT (int): Port number for MongoDB.
        MONGO_INITDB_DATABASE (str): Database name for MongoDB.
        MONGO_INITDB_ROOT_USERNAME (str): Root username for MongoDB.
        MONGO_INITDB_ROOT_PASSWORD (str): Root password for MongoDB.
        JWT_SECRET_KEY (str): Secret key for signing JWT access tokens.
        JWT_REFRESH_SECRET_KEY (str): Secret key for signing JWT refresh tokens.
        JWT_ALGORITHM (str): Algorithm used for JWT encoding/decoding.
        ACCESS_TOKEN_EXPIRE_MINUTES (int): Expiration time for access tokens in minutes.
        REFRESH_TOKEN_EXPIRE_DAYS (int): Expiration time for refresh tokens in days.
        KAFKA_BOOTSTRAP_SERVERS (str): Kafka broker addresses.
        KAFKA_CREDENTIALS_TOPIC (str): Kafka topic for user credentials.
    """

    # MongoDB Atlas
    MONGODB_USER_ATLAS: str = None
    MONGODB_PASS_ATLAS: str = None

    # JWT
    REFRESH_SECRET_KEY: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_PUBLIC_KEY: str
    JWT_PRIVATE_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 30 * 60

    TIMEOUT: int = 45

    # MongoDB
    MONGO_INITDB_ROOT_USERNAME: str = None
    MONGO_INITDB_ROOT_PASSWORD: str = None
    MONGO_INITDB_DATABASE: str = None
    DATABASE_URL: str = None
    MONGODB_PORT: str = None
    MONGODB_HOST: str = None

    # Kafka
    KAFKA_PORT: str = None
    KAFKA_HOST: str = None
    KAFKA_USER: Optional[str] = None

    class Config:
        env_file = ".env"


settings = Settings()


# Logging Configuration
log_config = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s [%(filename)s:%(lineno)d]",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
            "level": "DEBUG",
        },
        "file": {
            "class": "logging.FileHandler",
            "formatter": "detailed",
            "level": "DEBUG",
            "filename": "logs/app.log",
            "mode": "a",
        },
    },
    "root": {
        "handlers": ["console", "file"],
        "level": "INFO",
    },
    "loggers": {
        "uvicorn": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False,
        },
        "uvicorn.error": {
            "handlers": ["console", "file"],
            "level": "ERROR",
            "propagate": False,
        },
        "uvicorn.access": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}


def setup_logging():
    pass
    # Path("logs").mkdir(exist_ok=True)
    # logging.config.dictConfig(log_config)
    # coloredlogs.install(
    #     level="INFO", fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    # )


# def get_logger(name: str) -> logging.Logger:
#     """
#     Configures and retrieves a logger instance.

#     Args:
#         name (str): The name of the logger.

#     Returns:
#         logging.Logger: The configured logger.
#     """
#     logger = logging.getLogger(name)
#     logger.setLevel(logging.INFO)

#     # Create handlers
#     c_handler = logging.StreamHandler()
#     c_handler.setLevel(logging.INFO)

#     # Create formatters and add to handlers
#     c_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
#     c_handler.setFormatter(c_format)

#     # Add handlers to the logger
#     if not logger.handlers:
#         logger.addHandler(c_handler)

#     return logger
