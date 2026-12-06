import os

from dotenv import load_dotenv

load_dotenv()


def get_required(name: str) -> str:
    """Read a required setting from the environment, or fail with a clear message."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is missing. Add it to backend/.env.")
    return value