from types import SimpleNamespace

from app.services.job_runner_service import JobRunnerService


class FakeJobsRepo:
    def __init__(self) -> None:
        self.updates = []

    def update_job(self, job_id: str, status: str, current_step: str, posts_completed: int | None = None) -> None:
        self.updates.append((job_id, status, current_step, posts_completed))


class FakePostsRepo:
    def __init__(self) -> None:
        self.items = []

    def upsert_post(self, **kwargs) -> None:
        self.items.append(kwargs)


class FakeCommentsRepo:
    def __init__(self) -> None:
        self.items = []

    def upsert_comment(self, **kwargs) -> None:
        self.items.append(kwargs)


class FakeSessionService:
    def build_authenticated_client(self):
        return object()


class FakeScraper:
    def resolve_user_id(self, username: str) -> str:
        return "1"

    def fetch_posts(self, user_id: str, amount: int):
        return [SimpleNamespace(pk=1, media_type=1, code="A", caption_text="c", like_count=1, comment_count=1, view_count=0, user=SimpleNamespace(pk=2, username="u"), taken_at=None)]

    def fetch_comments(self, media_id: str, amount: int):
        return [SimpleNamespace(pk=9, text="x", created_at_utc=None, like_count=0, child_comment_count=0, user=SimpleNamespace(pk=3, username="c"))]

    def map_post(self, media):
        return {
            "post_id": "1",
            "post_type": "1",
            "url": "u",
            "caption": "c",
            "timestamp": None,
            "metrics": {},
            "owner": {},
            "raw_payload": {},
        }

    def map_comment(self, comment, post_id: str):
        return {
            "comment_id": "9",
            "post_id": post_id,
            "text": "x",
            "timestamp": None,
            "metrics": {},
            "owner": {},
            "raw_payload": {},
        }

    def throttle(self):
        return 0.0


def test_job_runner_completed(monkeypatch) -> None:
    jobs_repo = FakeJobsRepo()
    posts_repo = FakePostsRepo()
    comments_repo = FakeCommentsRepo()

    monkeypatch.setattr("app.services.job_runner_service.InstagramScraperService", lambda client: FakeScraper())

    runner = JobRunnerService(
        jobs_repo=jobs_repo,
        posts_repo=posts_repo,
        comments_repo=comments_repo,
        session_service=FakeSessionService(),
    )
    runner.run("job-1", "target", 1, 1)

    assert posts_repo.items
    assert comments_repo.items
    assert any(status == "completed" for _, status, _, _ in jobs_repo.updates)
