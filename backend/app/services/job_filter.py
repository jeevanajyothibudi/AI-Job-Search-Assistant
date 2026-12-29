import re

from datetime import datetime, timedelta, timezone

def classify_experience(job):
    title = (job.get("job_title") or "").lower()
    description = (job.get("_match_description") or job.get("job_description") or "").lower()

    senior_pattern = (
        r"\b(senior|sr|lead|principal|manager|"
        r"architect|director|staff)\b"
    )

    if re.search(senior_pattern, title):
        return "experienced"

    experience_pattern = (
        r"(\d+)\s*(?:[-–]\s*\d+)?"
        r"\s*\+?\s*(?:years?|yrs?)"
        r"(?:\s+of)?\s+"
        r"(?:\w+\s+){0,4}experience\b"
    )

    experience = re.findall(
        experience_pattern,
        description
    )

    if job.get("provider_experience_level") == "experienced":
        return "experienced"

    if experience:
        minimum_years = max(map(int, experience))

        if minimum_years > 1:
            return "experienced"

        if minimum_years == 1:
            return "one_year_required"

        return "entry_level"

    entry_pattern = (
        r"\b(fresher|freshers|entry.level|"
        r"graduate trainee|junior|intern|"
        r"internship|trainee)\b"
    )

    if re.search(entry_pattern, title):
        return "entry_level"

    if job.get("provider_experience_level") == "entry_level":
        return "entry_level"

    return "unknown"


def filter_jobs(jobs, experience_level="all"):
    filtered_jobs = []

    for job in jobs:
        classified_job = {
            **job,
            "experience_level": classify_experience(job)
        }

        if (
            experience_level == "all"
            or classified_job["experience_level"]
            == experience_level
        ):
            filtered_jobs.append(classified_job)


    return filtered_jobs

def filter_by_freshness(jobs, freshness="all"):
    if freshness == "all":
        return jobs

    time_limits = {
        "1h": timedelta(hours=1),
        "24h": timedelta(hours=24),
        "7d": timedelta(days=7)
    }

    if freshness not in time_limits:
        raise ValueError("Invalid freshness filter")

    now = datetime.now(timezone.utc)
    cutoff = now - time_limits[freshness]

    filtered_jobs = []

    for job in jobs:
        posted_at = job.get("posted_at")

        if not posted_at:
            continue

        try:
            posted_time = datetime.fromisoformat(
                posted_at.replace("Z", "+00:00")
            )

            if posted_time.tzinfo is None:
                posted_time = posted_time.replace(
                    tzinfo=timezone.utc
                )

            if cutoff <= posted_time <= now:
                filtered_jobs.append(job)

        except (ValueError, TypeError, AttributeError):
            continue

    return filtered_jobs