
import logging

import httpx

from app.core.config import settings
from app.services.job_cache import get_cached_jobs, cache_jobs

logger = logging.getLogger(__name__)


async def fetch_jobs(
    title: str,
    location: str = "",
    results_per_page: int = 10
):
    title = title.strip()
    location = location.strip()

    results_per_page = max(1, min(results_per_page, 50))

    # Generate a unique cache key
    cache_key = (
        settings.ADZUNA_COUNTRY,
        title.lower(),
        location.lower(),
        results_per_page
    )

    # Check cached results
    cached_jobs = get_cached_jobs(cache_key)

    if cached_jobs is not None:
        logger.info(
            "[CACHE HIT] Returning %s cached jobs",
            len(cached_jobs)
        )
        return cached_jobs

    if not settings.ADZUNA_APP_ID or not settings.ADZUNA_APP_KEY:
        raise RuntimeError("Adzuna credentials are missing.")

    logger.info("[CACHE MISS] Fetching jobs from Adzuna")

    url = (
        "https://api.adzuna.com/v1/api/jobs/"
        f"{settings.ADZUNA_COUNTRY}/search/1"
    )

    params = {
        "app_id": settings.ADZUNA_APP_ID,
        "app_key": settings.ADZUNA_APP_KEY,
        "what": title,
        "results_per_page": results_per_page,
        "sort_by": "date"
    }

    # Add location only when provided
    if location:
        params["where"] = location

    logger.info(
        "Adzuna search: country=%s, title=%s, location=%s, limit=%s",
        settings.ADZUNA_COUNTRY,
        title,
        location or "Any",
        results_per_page
    )

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"Adzuna API error: {exc.response.status_code}"
        ) from None

    except httpx.RequestError:
        raise RuntimeError(
            "Unable to connect to Adzuna."
        ) from None

    raw_jobs = data.get("results", [])

    logger.info(
        "Adzuna total matching jobs: %s",
        data.get("count", "Unknown")
    )

    logger.info(
        "Adzuna jobs returned on current page: %s",
        len(raw_jobs)
    )

    jobs = []

    for job in raw_jobs:
        jobs.append({
            "external_id": job.get("id"),
            "job_title": job.get("title"),
            "company_name": job.get("company", {}).get("display_name"),
            "location": job.get("location", {}).get("display_name"),
            "job_description": job.get("description"),
            "job_url": job.get("redirect_url"),
            "salary_min": job.get("salary_min"),
            "salary_max": job.get("salary_max"),
            "posted_at": job.get("created"),
            "source": "Adzuna"
        })

    logger.info(
        "Successfully processed %s Adzuna jobs",
        len(jobs)
    )

    # Store successful results in cache
    cache_jobs(cache_key, jobs)

    return jobs
