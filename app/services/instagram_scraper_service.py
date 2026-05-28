from datetime import datetime, timezone
from typing import Any

from instagrapi import Client

from app.core.config import get_settings
from app.utils.throttle import sleep_with_jitter


def _as_dict(value: Any) -> dict[str, Any]:
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if hasattr(value, "dict"):
        return value.dict()
    if hasattr(value, "__dict__"):
        return dict(value.__dict__)
    return {"value": str(value)}


class InstagramScraperService:
    """Extracts profile media and comment data from Instagram."""

    def __init__(self, client: Client):
        self.client = client
        self.settings = get_settings()

    def resolve_user_id(self, username: str) -> str:
        return str(self.client.user_id_from_username(username))

    def fetch_posts(self, user_id: str, amount: int) -> list[Any]:
        return self.client.user_medias(int(user_id), amount)

    def fetch_comments(self, media_id: str, amount: int) -> list[Any]:
        return self.client.media_comments(int(media_id), amount)

    def throttle(self) -> float:
        return sleep_with_jitter(self.settings.throttle_min_seconds, self.settings.throttle_max_seconds)

    @staticmethod
    def map_post(media: Any) -> dict[str, Any]:
        raw = _as_dict(media)
        return {
            "post_id": str(getattr(media, "pk", raw.get("pk"))),
            "post_type": str(getattr(media, "media_type", raw.get("media_type", "unknown"))),
            "url": getattr(media, "code", None) and f"https://www.instagram.com/p/{getattr(media, 'code')}/",
            "caption": getattr(getattr(media, "caption_text", None), "strip", lambda: None)() if getattr(media, "caption_text", None) else None,
            "timestamp": getattr(media, "taken_at", None),
            "metrics": {
                "likes_count": getattr(media, "like_count", None),
                "comments_count": getattr(media, "comment_count", None),
                "views_count": getattr(media, "view_count", None),
            },
            "owner": {
                "id": str(getattr(media.user, "pk", "")) if getattr(media, "user", None) else None,
                "username": getattr(media.user, "username", None) if getattr(media, "user", None) else None,
            },
            "raw_payload": raw,
        }

    @staticmethod
    def map_comment(comment: Any, post_id: str) -> dict[str, Any]:
        raw = _as_dict(comment)
        created_at = getattr(comment, "created_at_utc", None)
        if isinstance(created_at, (int, float)):
            created_at = datetime.fromtimestamp(created_at, timezone.utc)

        return {
            "comment_id": str(getattr(comment, "pk", raw.get("pk"))),
            "post_id": post_id,
            "text": getattr(comment, "text", "") or "",
            "timestamp": created_at,
            "metrics": {
                "likes_count": getattr(comment, "like_count", None),
                "replies_count": getattr(comment, "child_comment_count", None),
            },
            "owner": {
                "id": str(getattr(comment.user, "pk", "")) if getattr(comment, "user", None) else None,
                "username": getattr(comment.user, "username", None) if getattr(comment, "user", None) else None,
            },
            "raw_payload": raw,
        }
