import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.api.schemas import JobStatusResponse, ScrapeProfileRequest, ScrapeProfileResponse
from app.core.config import get_settings
from app.db.repositories.jobs_repo import JobsRepository
from app.services.job_runner_service import JobRunnerService

router = APIRouter()

jobs_repo = JobsRepository()
job_runner_service = JobRunnerService()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/v1/scrape/profile", response_model=ScrapeProfileResponse, status_code=202)
def scrape_profile(request: ScrapeProfileRequest, background_tasks: BackgroundTasks) -> ScrapeProfileResponse:
    settings = get_settings()
    total_posts_targeted = request.total_posts_targeted or settings.default_posts_targeted
    max_comments_per_post = request.max_comments_per_post or settings.default_comments_per_post

    job_id = str(uuid.uuid4())
    jobs_repo.create_job(job_id, request.target_username, total_posts_targeted)

    background_tasks.add_task(
        job_runner_service.run,
        job_id,
        request.target_username,
        total_posts_targeted,
        max_comments_per_post,
    )
    return ScrapeProfileResponse(job_id=job_id, status="queued")


@router.get("/v1/jobs/{job_id}", response_model=JobStatusResponse)
def get_job(job_id: str) -> JobStatusResponse:
    job = jobs_repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatusResponse(**job)
