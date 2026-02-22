from .posts import Post
from .users import User


def gather_models() -> list:
    """
    Gathers all the models in the application.

    Returns:
        list: A list of all the models in the application.
    """
    return [
        User,
        Post,
    ]
