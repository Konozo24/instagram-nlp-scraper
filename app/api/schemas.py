from datetime import datetime

from pydantic import BaseModel, Field


class ScrapeProfileRequest(BaseModel):
    target_username: str = Field(..., min_length=1)
    total_posts_targeted: int = Field(default=5, ge=1, le=50)
    max_comments_per_post: int = Field(default=50, ge=1, le=200)


class ScrapeProfileResponse(BaseModel):
    job_id: str
    status: str


class JobStatusResponse(BaseModel):
    id: str
    target_username: str
    status: str
    current_step: str | None
    posts_completed: int
    total_posts_targeted: int
    created_at: datetime | None
    updated_at: datetime | None
