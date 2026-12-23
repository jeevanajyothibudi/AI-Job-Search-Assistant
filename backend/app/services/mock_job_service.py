from datetime import datetime, timedelta, timezone


async def fetch_mock_jobs(
    title: str,
    location: str = "",
    results_per_page: int = 10
):
    now = datetime.now(timezone.utc)

    jobs = []

    for i in range(min(results_per_page, 50)):
        jobs.append({
            "external_id": f"mock-{i + 1}",
            "job_title": title,
            "company_name": f"Demo Company {i + 1}",
            "location": location or "Hyderabad, India",
            "job_description": (
                "Looking for candidates with Python, "
                "SQL, Java, REST API and Git skills. "
                "Freshers are welcome to apply."
            ),
            "job_url": "https://example.com",
            "salary_min": 350000,
            "salary_max": 600000,
            "posted_at": (
                now - timedelta(minutes=i * 10)
            ).isoformat(),
            "source": "Mock"
        })

    return jobs