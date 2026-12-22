from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import get_current_user
from app.services.adzuna_service import fetch_jobs
from app.services.job_filter import filter_jobs

router = APIRouter(
    prefix="/discover",
    tags=["Job Discovery"]
)


@router.get("/jobs")
async def discover_jobs(
    title: str = Query(..., min_length=2, max_length=100),
    location: str = Query("", max_length=100),
    limit: int = Query(10, ge=1, le=20),
    experience_level: Literal[
        "all",
        "entry_level",
        "one_year_required",
        "experienced",
        "unknown"
    ] = "all",
    current_user=Depends(get_current_user)
):
    try:
        jobs = await fetch_jobs(
            title=title.strip(),
            location=location.strip(),
            results_per_page=limit
        )

        filtered_jobs = filter_jobs(
            jobs,
            experience_level
        )

        return {
            "total_fetched": len(jobs),
            "count": len(filtered_jobs),
            "experience_level": experience_level,
            "jobs": filtered_jobs
        }

    except RuntimeError as error:
        print(f"[ADZUNA ERROR] {error}")

        raise HTTPException(
            status_code=502,
            detail="Unable to fetch jobs from Adzuna."
        ) from None