import re


def classify_experience(job):
    title = (job.get("job_title") or "").lower()
    description = (job.get("job_description") or "").lower()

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