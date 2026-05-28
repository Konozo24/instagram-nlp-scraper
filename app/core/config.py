import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str
    log_level: str
    ig_username: str
    ig_password: str
    default_posts_targeted: int
    default_comments_per_post: int
    throttle_min_seconds: int
    throttle_max_seconds: int


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is required")
    ig_username = os.getenv("IG_USERNAME")
    ig_password = os.getenv("IG_PASSWORD")
    if not ig_username or not ig_password:
        raise RuntimeError("IG_USERNAME and IG_PASSWORD are required")

    return Settings(
        database_url=database_url,
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        ig_username=ig_username,
        ig_password=ig_password,
        default_posts_targeted=int(os.getenv("DEFAULT_POSTS_TARGETED", "5")),
        default_comments_per_post=int(os.getenv("DEFAULT_COMMENTS_PER_POST", "50")),
        throttle_min_seconds=int(os.getenv("THROTTLE_MIN_SECONDS", "5")),
        throttle_max_seconds=int(os.getenv("THROTTLE_MAX_SECONDS", "12")),
    )
