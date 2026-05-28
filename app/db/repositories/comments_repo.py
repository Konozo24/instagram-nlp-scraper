from datetime import datetime
from typing import Any

from app.db.client import get_db_connection


class CommentsRepository:
    """Data access for comments table."""

    def upsert_comment(
        self,
        comment_id: str,
        post_id: str,
        text: str,
        timestamp: datetime | None,
        metrics: dict[str, Any],
        owner: dict[str, Any],
        raw_payload: dict[str, Any],
    ) -> None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO comments (
                        id, post_id, platform, text, timestamp, metrics, owner, nlp_analysis, raw_payload, created_at
                    ) VALUES (%s, %s, 'instagram', %s, %s, %s, %s, NULL, %s, NOW())
                    ON CONFLICT (id)
                    DO UPDATE SET
                        post_id = EXCLUDED.post_id,
                        text = EXCLUDED.text,
                        timestamp = EXCLUDED.timestamp,
                        metrics = EXCLUDED.metrics,
                        owner = EXCLUDED.owner,
                        raw_payload = EXCLUDED.raw_payload
                    """,
                    (comment_id, post_id, text, timestamp, metrics, owner, raw_payload),
                )
