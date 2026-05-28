# Instagram NLP Scraper Service

## Architecture
- `main.py`: FastAPI bootstrap only.
- `app/api`: HTTP routes and request/response schemas.
- `app/services`: business logic (session handling, scraping, job orchestration).
- `app/db/repositories`: table-focused data access.
- `app/core`: config and logging setup.
- `app/utils`: shared utilities like request throttling.

## Endpoints
- `GET /health`
- `POST /v1/scrape/profile`
- `GET /v1/jobs/{job_id}`

## Required Database Tables
- `app_config`
- `scrape_jobs`
- `posts`
- `comments`

## app_config Records
- `id=ig_session`, `settings={...instagrapi session settings...}`

Instagram credentials are read from environment variables only:
- `IG_USERNAME`
- `IG_PASSWORD`

## Run Locally
```bash
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 10000
```

## Run Tests
```bash
pytest -q
```
