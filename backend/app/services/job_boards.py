"""Aggregate public employer job boards without sending applicant data."""
import asyncio
import html
import logging
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit

import httpx

from app.core.config import settings
from app.services.greenhouse import read_board
from app.services.job_cache import cache_jobs, get_cached_jobs

logger = logging.getLogger(__name__)


def board_names(value):
    # Only configured board names, never user-supplied URLs or query parameters.
    return sorted({
        board.strip() for board in value.split(",")
        if re.fullmatch(r"[A-Za-z0-9_-]+", board.strip())
    })


def publication_time(value):
    try:
        date = datetime.fromisoformat(value)
        return date.astimezone(timezone.utc).isoformat() if date.tzinfo else None
    except (TypeError, ValueError, OverflowError):
        return None


def plain_html(markup):
    return html.unescape(re.sub(r"<[^>]*>", " ", markup or ""))


def location_text(locations):
    return ", ".join(dict.fromkeys(
        loc.strip() for loc in locations if isinstance(loc, str) and loc.strip()
    ))


def normalize(source, board, item):
    if source == "Ashby":
        # Unlisted postings are not intended for public discovery.
        if item.get("isListed") is not True:
            return None
        title = item["title"]
        locations = [item.get("location")]
        address = (item.get("address") or {}).get("postalAddress") or {}
        locations += [address.get("addressRegion"), address.get("addressCountry")]
        for loc in item.get("secondaryLocations") or []:
            locations.append(loc.get("location"))
            address = loc.get("address") or {}
            locations += [address.get("addressRegion"), address.get("addressCountry")]
        if item.get("workplaceType") == "Remote":
            locations.append("Remote")
        url = item.get("applyUrl") or item["jobUrl"]
        uid = item.get("id") or urlsplit(item["jobUrl"]).path.rstrip("/").split("/")[-1]
        # Ashby reports the most recent publication, which may be a republication.
        posted = publication_time(item.get("publishedAt"))
        hosts = {"jobs.ashbyhq.com"}
        parts = [item.get("descriptionPlain") or plain_html(item.get("descriptionHtml"))]
    elif source == "Lever":
        title = item["text"]
        categories = item.get("categories") or {}
        locations = [categories.get("location"), *(categories.get("allLocations") or [])]
        if item.get("workplaceType") == "remote":
            locations.append("Remote")
        if item.get("country") == "IN":
            locations.append("India")
        url = item.get("applyUrl") or item["hostedUrl"]
        uid = item["id"]
        # createdAt is not a publication date. Do not fabricate freshness.
        posted = None
        hosts = {"jobs.lever.co", "jobs.eu.lever.co"}
        parts = [item.get("descriptionPlain") or plain_html(item.get("description"))]
        # Lever exposes requirements and qualifications in separate list sections.
        for section in item.get("lists") or []:
            parts.extend([section.get("text"), plain_html(section.get("content"))])
        parts.append(item.get("additionalPlain") or plain_html(item.get("additional")))
    else:
        raise ValueError("Unknown job board provider")

    link = urlsplit(url)
    identity = f"{board}:{uid}"
    if (not isinstance(uid, str) or not uid.strip() or not title.strip()
            or len(identity) > 150 or link.scheme != "https" or link.netloc not in hosts
            or not link.path.strip("/")):
        return None

    return {
        "source": source,
        "external_id": identity,
        "job_title": title.strip(),
        "company_name": board[0].upper() + board[1:],
        "location": location_text(locations),
        "job_description": " ".join(" ".join(
            part for part in parts if isinstance(part, str)
        ).split()),
        "job_url": url,
        "posted_at": posted,
    }


async def read_public(client, source, board):
    key = (source, board)
    cached = get_cached_jobs(key)
    if cached is not None:
        return cached
    if source == "Lever":
        url = f"https://api.lever.co/v0/postings/{board}"
        params = {"mode": "json"}
    elif source == "Ashby":
        url = f"https://api.ashbyhq.com/posting-api/job-board/{board}"
        params = {}
    else:
        raise ValueError("Unknown job board provider")

    try:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        items = data if source == "Lever" else data["jobs"]
        if not isinstance(items, list):
            raise ValueError("Expected a job list")
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        logger.warning("%s board unavailable: %s", source, board)
        return None

    jobs = {}
    for item in items:
        try:
            job = normalize(source, board, item)
            if job:
                jobs[job["external_id"]] = job
        except (AttributeError, KeyError, TypeError, ValueError):
            logger.warning("Skipped malformed posting on %s board %s", source, board)
    result = list(jobs.values())
    cache_jobs(key, result)
    return result


async def fetch_jobs(title, location="", results_per_page=None):
    async with httpx.AsyncClient(timeout=25) as client:
        requests = [read_board(client, board) for board in board_names(settings.GREENHOUSE_BOARDS)]
        for source, boards in (("Lever", settings.LEVER_BOARDS), ("Ashby", settings.ASHBY_BOARDS)):
            requests.extend(read_public(client, source, board) for board in board_names(boards))
        batches = await asyncio.gather(*requests)

    if all(batch is None for batch in batches):
        raise RuntimeError("Job boards unavailable")

    words = title.casefold().split()
    place = location.strip().casefold()
    jobs = {}
    for batch in batches:
        for job in batch or []:
            if (all(word in job["job_title"].casefold() for word in words)
                    and place in job["location"].casefold()):
                jobs[job["source"], job["external_id"]] = job
    results = sorted(jobs.values(), key=lambda job: job["posted_at"] or "", reverse=True)
    return results[:results_per_page]
