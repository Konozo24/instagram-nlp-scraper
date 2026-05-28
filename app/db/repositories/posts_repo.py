from datetime import datetime
from typing import Any

from app.db.client import get_db_connection


class PostsRepository:
    """Data access for posts table."""

    def upsert_post(
        self,
        post_id: str,
        post_type: str | None,
        url: str | None,
        caption: str | None,
        timestamp: datetime | None,
        metrics: dict[str, Any],
        owner: dict[str, Any],
        raw_payload: dict[str, Any],
    ) -> None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO posts (id, platform, type, url, caption, timestamp, metrics, owner, raw_payload, created_at)
                    VALUES (%s, 'instagram', %s, %s, %s, %s, %s, %s, %s, NOW())
                    ON CONFLICT (id)
                    DO UPDATE SET
                        type = EXCLUDED.type,
                        url = EXCLUDED.url,
                        caption = EXCLUDED.caption,
                        timestamp = EXCLUDED.timestamp,
                        metrics = EXCLUDED.metrics,
                        owner = EXCLUDED.owner,
                        raw_payload = EXCLUDED.raw_payload
                    """,
                    (post_id, post_type, url, caption, timestamp, metrics, owner, raw_payload),
                )
