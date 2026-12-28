"""Public Greenhouse boards. Cache listings only, never applicant data."""
import asyncio
import html
import logging
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit

import httpx

from app.core.config import settings
from app.services.job_cache import cache_jobs, get_cached_jobs


def normalize(board, item):
    url = item.get("absolute_url") or ""
    if not item.get("id") or not item.get("title") or urlsplit(url).scheme != "https":
        return None
    # updated_at can refer to edits to a years-old posting.
    try:
        published = datetime.fromisoformat(item["first_published"])
        posted = published.astimezone(timezone.utc).isoformat() if published.tzinfo else None
    except (KeyError, TypeError, ValueError):
        posted = None
    markup = html.unescape(item.get("content") or "")
    description = html.unescape(re.sub(r"<[^>]*>", " ", markup))
    return {
        "source": "Greenhouse",
        "external_id": f"{board}:{item['id']}",
        "job_title": item["title"].strip(),
        "company_name": item.get("company_name") or board.title(),
        "location": (item.get("location") or {}).get("name") or "",
        "job_description": " ".join(description.split()),
        "job_url": url,
        "posted_at": posted,
    }


async def read_board(client, board):
    cached = get_cached_jobs(board)
    if cached is not None:
        return cached
    try:
        response = await client.get(
            f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true"
        )
        response.raise_for_status()
        items = response.json()["jobs"]
        jobs = [job for item in items if (job := normalize(board, item))]
    except (httpx.HTTPError, KeyError, TypeError, ValueError, AttributeError):
        logging.warning("Greenhouse board unavailable: %s", board)
        return None
    cache_jobs(board, jobs)
    return jobs


async def fetch_jobs(title, location="", results_per_page=None):
    boards = {b.strip() for b in settings.GREENHOUSE_BOARDS.split(",") if b.strip()}
    async with httpx.AsyncClient(timeout=25) as client:
        batches = await asyncio.gather(*(read_board(client, b) for b in boards))
    if not any(batch is not None for batch in batches):
        raise RuntimeError("Greenhouse boards unavailable")
    words = title.casefold().split()
    jobs = [
        job for batch in batches if batch for job in batch
        if all(word in job["job_title"].casefold() for word in words)
        and location.strip().casefold() in job["location"].casefold()
    ]
    jobs.sort(key=lambda job: job["posted_at"] or "", reverse=True)
    return jobs[:results_per_page]
