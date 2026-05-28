from typing import Any

from app.db.client import get_db_connection


class AppConfigRepository:
    """Data access for app_config table."""

    SESSION_ID = "ig_session"

    def get_settings(self, config_id: str) -> dict[str, Any] | None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT settings FROM app_config WHERE id = %s", (config_id,))
                row = cur.fetchone()
                return row["settings"] if row else None

    def upsert_settings(self, config_id: str, settings: dict[str, Any]) -> None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO app_config (id, settings, updated_at)
                    VALUES (%s, %s, NOW())
                    ON CONFLICT (id)
                    DO UPDATE SET settings = EXCLUDED.settings, updated_at = NOW()
                    """,
                    (config_id, settings),
                )

    def get_session(self) -> dict[str, Any] | None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT settings FROM app_config WHERE id = %s", (self.SESSION_ID,))
                row = cur.fetchone()
                return row["settings"] if row else None

    def save_session(self, settings: dict[str, Any]) -> None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO app_config (id, settings, updated_at)
                    VALUES (%s, %s, NOW())
                    ON CONFLICT (id)
                    DO UPDATE SET settings = EXCLUDED.settings, updated_at = NOW()
                    """,
                    (self.SESSION_ID, settings),
                )
