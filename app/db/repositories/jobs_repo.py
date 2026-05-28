from app.db.client import get_db_connection


class JobsRepository:
    """Data access for scrape_jobs table."""

    def create_job(self, job_id: str, target_username: str, total_posts_targeted: int) -> None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO scrape_jobs (
                        id, target_username, status, current_step, posts_completed, total_posts_targeted, created_at, updated_at
                    ) VALUES (%s, %s, 'queued', 'queued', 0, %s, NOW(), NOW())
                    """,
                    (job_id, target_username, total_posts_targeted),
                )

    def update_job(self, job_id: str, status: str, current_step: str, posts_completed: int | None = None) -> None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                if posts_completed is None:
                    cur.execute(
                        """
                        UPDATE scrape_jobs
                        SET status = %s, current_step = %s, updated_at = NOW()
                        WHERE id = %s
                        """,
                        (status, current_step, job_id),
                    )
                else:
                    cur.execute(
                        """
                        UPDATE scrape_jobs
                        SET status = %s, current_step = %s, posts_completed = %s, updated_at = NOW()
                        WHERE id = %s
                        """,
                        (status, current_step, posts_completed, job_id),
                    )

    def get_job(self, job_id: str) -> dict | None:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM scrape_jobs WHERE id = %s", (job_id,))
                return cur.fetchone()
