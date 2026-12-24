
import httpx
from app.core.config import settings
from app.services.job_cache import get_cached_jobs, cache_jobs


async def fetch_jobs(
    title: str,
    location: str = "",
    results_per_page: int = 10
):
    results_per_page = max(1, min(results_per_page, 50))

    # Generate a unique cache key
    cache_key = (
        settings.ADZUNA_COUNTRY,
        title.strip().lower(),
        location.strip().lower(),
        results_per_page
    )

    # Check cached results
    cached_jobs = get_cached_jobs(cache_key)

    if cached_jobs is not None:
        print("[CACHE HIT] Returning cached jobs")
        return cached_jobs

    if not settings.ADZUNA_APP_ID or not settings.ADZUNA_APP_KEY:
        raise RuntimeError("Adzuna credentials are missing.")

    print("[CACHE MISS] Fetching jobs from Adzuna")

    url = (
        "https://api.adzuna.com/v1/api/jobs/"
        f"{settings.ADZUNA_COUNTRY}/search/1"
    )

    params = {
        "app_id": settings.ADZUNA_APP_ID,
        "app_key": settings.ADZUNA_APP_KEY,
        "title_only": title,
        "where": location,
        "results_per_page": results_per_page,
        "sort_by": "date"
    }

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

    jobs = []

    for job in data.get("results", []):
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

    # Store successful results in cache
    cache_jobs(cache_key, jobs)

    return jobs
