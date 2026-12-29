"""Read-only India/APAC remote job discovery with provider-specific freshness."""
import asyncio
import hashlib
import html
import logging
import re
from datetime import datetime, timezone
from time import monotonic
from urllib.parse import urlsplit

import httpx

from app.core.config import settings
from app.services.job_cache import cache_jobs, get_cached_jobs

logger = logging.getLogger(__name__)
REMOTE_SOURCES = {"Jobicy", "Himalayas"}
JOBICY_URL = "https://jobicy.com/api/jobs"
HIMALAYAS_URL = "https://himalayas.app/jobs/api/search"
JOBICY_CACHE_SECONDS = 3600
HIMALAYAS_CACHE_SECONDS = 3600
JOBICY_MAX_PAGES = 3
HIMALAYAS_MAX_PAGES = 3

# One lazy feed synchronization per process per hour, not one per search.
# Keep it separate from the evictable ATS search cache.
_jobicy_lock = asyncio.Lock()
_jobicy_jobs = None
_jobicy_refresh_after = 0.0
_himalayas_lock = asyncio.Lock()
_himalayas_retry_after = 0.0


def clean_text(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", value or "")).split())


def iso_time(value, unix=False):
    try:
        if unix:
            if isinstance(value, bool):
                return None
            result = datetime.fromtimestamp(float(value), tz=timezone.utc)
        else:
            result = datetime.fromisoformat(value)
            if result.tzinfo is None:
                return None
        return result.astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def valid_link(url, host):
    if not isinstance(url, str):
        return False
    parts = urlsplit(url)
    return parts.scheme == "https" and parts.netloc == host and bool(parts.path.strip("/"))


def available(job):
    expiry = job.get("expires_at")
    return not expiry or datetime.fromisoformat(expiry) > datetime.now(timezone.utc)


def source_level(values):
    levels = {str(v).casefold() for v in values or []}
    if levels & {"director", "senior", "midweight", "mid-level", "manager", "executive"}:
        return "experienced"
    if levels & {"entry-level", "junior", "internship", "intern"}:
        return "entry_level"
    return None


def normalize_jobicy(item):
    uid = str(item.get("id") or "")
    title, company = item["jobTitle"].strip(), item["companyName"].strip()
    url = item.get("url")
    if (not uid.isdigit() or len(uid) > 30 or not title or not company
            or not valid_link(url, "jobicy.com")):
        return None
    # Jobicy has no India-specific geo slug. Accept its APAC and worldwide
    # listings only; users must still confirm country eligibility with employer.
    geo = item.get("jobGeo")
    regions = {part.strip().casefold() for part in (geo or "").split(",")}
    if not regions.intersection({"anywhere", "apac", "india", "worldwide"}):
        return None
    expiry = iso_time(item.get("expiryDate"))
    if item.get("expiryDate") and not expiry:
        return None
    description = clean_text(item.get("jobDescription"))
    excerpt = clean_text(item.get("jobExcerpt")) or description[:900]
    job = {
        "source": "Jobicy", "external_id": uid,
        "job_title": title, "company_name": company,
        "location": f"Remote — {geo}",
        "job_url": url, "source_url": url,
        "job_description": excerpt[:1200],
        "_match_description": description or excerpt,
        "posted_at": iso_time(item.get("pubDate")),
        "expires_at": expiry,
        "provider_experience_level": source_level([
            *(item.get("jobLevelSlugs") or []), *(item.get("jobTypeSlugs") or [])
        ]),
    }
    return job if available(job) else None


def normalize_himalayas(item):
    title, company = item["title"].strip(), item["companyName"].strip()
    guid, url = item.get("guid"), item.get("applicationLink")
    if (not title or not company or not isinstance(guid, str) or not guid
            or not valid_link(url, "himalayas.app")):
        return None
    locations = item.get("locationRestrictions")
    timezones = item.get("timezoneRestrictions")
    # Missing location data is not evidence of worldwide eligibility.
    if not isinstance(locations, list) or not isinstance(timezones, list):
        return None
    if locations and "india" not in {str(loc).casefold() for loc in locations}:
        return None
    if timezones and 5.5 not in timezones:
        return None
    expiry = iso_time(item.get("expiryDate"), unix=True)
    if not expiry:
        return None
    description = clean_text(item.get("description"))
    excerpt = clean_text(item.get("excerpt")) or description[:900]
    # Himalayas pubDate means last update, not original publication. Keep
    # it separate so a bump/edit never passes a publication freshness filter.
    job = {
        "source": "Himalayas",
        "external_id": hashlib.sha256(guid.encode()).hexdigest(),
        "job_title": title, "company_name": company,
        "location": "Remote — India eligible" if locations else "Remote — Worldwide",
        "job_url": url, "source_url": guid if valid_link(guid, "himalayas.app") else url,
        "job_description": excerpt[:1200],
        "_match_description": description or excerpt,
        "posted_at": None, "updated_at": iso_time(item.get("pubDate"), unix=True),
        "expires_at": expiry,
        "provider_experience_level": source_level(item.get("seniority")),
    }
    return job if available(job) else None


def safe_normalize(normalizer, items):
    jobs = {}
    for item in items:
        try:
            job = normalizer(item)
            if job:
                jobs[job["external_id"]] = job
        except (AttributeError, KeyError, TypeError, ValueError):
            logger.warning("Skipped malformed remote posting")
    return jobs


def live_jobs(jobs):
    return None if jobs is None else [dict(job) for job in jobs if available(job)]


def retry_seconds(response, fallback):
    try:
        return max(fallback, float(response.headers.get("Retry-After", fallback)))
    except (ValueError, TypeError):
        return fallback


async def fetch_jobicy(client):
    global _jobicy_jobs, _jobicy_refresh_after
    async with _jobicy_lock:
        if monotonic() < _jobicy_refresh_after:
            return live_jobs(_jobicy_jobs)

        _jobicy_refresh_after = monotonic() + JOBICY_CACHE_SECONDS
        params = {"count": 100, "geo": "apac,anywhere", "order": "newest"}
        jobs = {}
        seen_cursors = set()
        completed_page = False
        for _ in range(JOBICY_MAX_PAGES):
            try:
                response = await client.get(JOBICY_URL, params=params, timeout=10)
                if response.status_code == 429:
                    _jobicy_refresh_after = max(
                        _jobicy_refresh_after, monotonic() + retry_seconds(response, 3600)
                    )
                response.raise_for_status()
                data = response.json()
                items = data["jobs"]
                if data.get("success") is False or not isinstance(items, list):
                    raise ValueError("Invalid feed")
                completed_page = True
                jobs.update(safe_normalize(normalize_jobicy, items))
                cursor = data.get("nextCursor")
                if not data.get("hasMore") or not isinstance(cursor, str) or cursor in seen_cursors:
                    break
                seen_cursors.add(cursor)
                params["cursor"] = cursor
            except (httpx.HTTPError, KeyError, TypeError, ValueError):
                logger.warning("Jobicy feed temporarily unavailable")
                break
        # Do not present an old failed-refresh snapshot as a current feed.
        _jobicy_jobs = list(jobs.values()) if completed_page else None
        return live_jobs(_jobicy_jobs)


async def fetch_himalayas(client, title):
    global _himalayas_retry_after
    query = " ".join(title.casefold().split())
    key = ("Himalayas", "IN", query)

    async with _himalayas_lock:
        cached = get_cached_jobs(key)
        if cached is not None:
            return live_jobs(cached)
        if monotonic() < _himalayas_retry_after:
            return None
        params = {"q": title.strip(), "country": "IN", "sort": "recent"}
        # Optional free read-only key; never send it to another provider.
        headers = {}
        if settings.HIMALAYAS_API_KEY:
            headers["Authorization"] = f"Bearer {settings.HIMALAYAS_API_KEY}"
        jobs = {}
        completed_page = False
        for page in range(1, HIMALAYAS_MAX_PAGES + 1):
            try:
                response = await client.get(HIMALAYAS_URL, params={**params, "page": page},
                                            headers=headers, timeout=10)
                if response.status_code in {429, 503}:
                    _himalayas_retry_after = monotonic() + retry_seconds(response, 300)
                response.raise_for_status()
                data = response.json()
                items = data["jobs"]
                if not isinstance(items, list):
                    raise ValueError("Invalid feed")
                completed_page = True
                jobs.update(safe_normalize(normalize_himalayas, items))
                if not items or len(items) < 20:
                    break
            except (httpx.HTTPError, KeyError, TypeError, ValueError):
                logger.warning("Himalayas search temporarily unavailable")
                break
        if not completed_page:
            return None
        result = list(jobs.values())
        cache_jobs(key, result, ttl=HIMALAYAS_CACHE_SECONDS)
        return live_jobs(result)
