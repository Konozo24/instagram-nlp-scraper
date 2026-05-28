import logging

from app.db.repositories.comments_repo import CommentsRepository
from app.db.repositories.jobs_repo import JobsRepository
from app.db.repositories.posts_repo import PostsRepository
from app.services.instagram_scraper_service import InstagramScraperService
from app.services.instagram_session_service import InstagramSessionService

logger = logging.getLogger(__name__)


class JobRunnerService:
    """Runs a scrape job end-to-end and tracks progress."""

    def __init__(
        self,
        jobs_repo: JobsRepository | None = None,
        posts_repo: PostsRepository | None = None,
        comments_repo: CommentsRepository | None = None,
        session_service: InstagramSessionService | None = None,
    ):
        self.jobs_repo = jobs_repo or JobsRepository()
        self.posts_repo = posts_repo or PostsRepository()
        self.comments_repo = comments_repo or CommentsRepository()
        self.session_service = session_service or InstagramSessionService()

    def run(self, job_id: str, target_username: str, total_posts_targeted: int, max_comments_per_post: int) -> None:
        try:
            self.jobs_repo.update_job(job_id, "running", "initializing_session")
            client = self.session_service.build_authenticated_client()
            scraper = InstagramScraperService(client)

            self.jobs_repo.update_job(job_id, "running", "resolving_profile")
            user_id = scraper.resolve_user_id(target_username)

            self.jobs_repo.update_job(job_id, "running", "fetching_posts")
            medias = scraper.fetch_posts(user_id, total_posts_targeted)

            posts_completed = 0
            for media in medias:
                mapped_post = scraper.map_post(media)
                self.posts_repo.upsert_post(**mapped_post)
                scraper.throttle()

                self.jobs_repo.update_job(job_id, "running", f"fetching_comments_for_post_{mapped_post['post_id']}", posts_completed)
                comments = scraper.fetch_comments(mapped_post["post_id"], max_comments_per_post)
                for comment in comments:
                    mapped_comment = scraper.map_comment(comment, mapped_post["post_id"])
                    self.comments_repo.upsert_comment(**mapped_comment)
                    scraper.throttle()

                posts_completed += 1
                self.jobs_repo.update_job(job_id, "running", "processing_posts", posts_completed)

            self.jobs_repo.update_job(job_id, "completed", "done", posts_completed)
        except Exception as exc:
            logger.exception("Job failed", extra={"job_id": job_id})
            self.jobs_repo.update_job(job_id, "failed", f"error: {str(exc)[:200]}")
