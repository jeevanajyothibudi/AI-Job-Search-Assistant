import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import httpx

from app.core.config import settings
from app.schemas.job import JobCreate
from app.services.job_boards import fetch_jobs, normalize, read_public
from app.services.job_cache import job_cache
from app.services.job_filter import filter_by_freshness, filter_jobs

NOW = datetime.now(timezone.utc)
RECENT = (NOW - timedelta(minutes=20)).isoformat()
OLD = (NOW - timedelta(days=8)).isoformat()


def lever(uid="same", **kwargs):
    return {
        "id": uid, "text": "Python Developer Intern",
        "categories": {"location": "Bengaluru", "allLocations": ["Bengaluru", "Hyderabad"]},
        "descriptionPlain": "Python and SQL",
        "lists": [{"text": "Requirements", "content": "<li>FastAPI &amp; Docker</li>"}],
        "createdAt": int(NOW.timestamp() * 1000),
        "hostedUrl": f"https://jobs.lever.co/same/{uid}",
        "applyUrl": f"https://jobs.lever.co/same/{uid}/apply",
        **kwargs,
    }


def ashby(uid="same", **kwargs):
    return {
        "id": uid, "title": "Python Developer Intern",
        "location": "Bengaluru", "secondaryLocations": [{"location": "Hyderabad"}],
        "address": {"postalAddress": {"addressCountry": "India"}},
        "descriptionPlain": "Python and SQL", "isListed": True,
        "publishedAt": RECENT,
        "jobUrl": f"https://jobs.ashbyhq.com/same/{uid}",
        "applyUrl": f"https://jobs.ashbyhq.com/same/{uid}/application",
        **kwargs,
    }


def greenhouse(uid=7):
    return {
        "id": uid, "title": "Python Developer Intern", "company_name": "Test",
        "location": {"name": "Hyderabad"}, "content": "Python",
        "first_published": OLD, "updated_at": RECENT,
        "absolute_url": f"https://job-boards.greenhouse.io/same/jobs/{uid}",
    }


class JobBoardsTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        job_cache.clear()
        self.addCleanup(job_cache.clear)
        self.boards = patch.multiple(
            settings, GREENHOUSE_BOARDS="same", LEVER_BOARDS="same", ASHBY_BOARDS="same"
        )
        self.boards.start()
        self.addCleanup(self.boards.stop)

    def test_lever_requirements_and_unknown_publication(self):
        job = normalize("Lever", "same", lever())
        self.assertEqual(job["source"], "Lever")
        self.assertEqual(job["external_id"], "same:same")
        self.assertIsNone(job["posted_at"])
        self.assertIn("FastAPI & Docker", job["job_description"])
        self.assertIn("Hyderabad", job["location"])
        self.assertEqual(job["job_url"], lever()["applyUrl"])
        self.assertEqual(filter_by_freshness([job], "1h"), [])

    def test_ashby_only_listed_and_stable_id(self):
        job = normalize("Ashby", "same", ashby())
        self.assertEqual(job["source"], "Ashby")
        self.assertEqual(job["external_id"], "same:same")
        self.assertIn("Hyderabad", job["location"])
        self.assertIn("India", job["location"])
        self.assertEqual(filter_by_freshness([job], "1h"), [job])
        self.assertIsNone(normalize("Ashby", "same", ashby(isListed=False)))
        self.assertIsNone(normalize("Ashby", "same", ashby(isListed=None)))
        self.assertEqual(
            normalize("Ashby", "same", ashby(id=None))["external_id"], job["external_id"]
        )

    def test_invalid_dates_and_links(self):
        self.assertIsNone(normalize("Ashby", "same", ashby(publishedAt="bad"))["posted_at"])
        self.assertIsNone(normalize("Ashby", "same", ashby(publishedAt="2025-01-01T00:00:00"))["posted_at"])
        self.assertIsNone(normalize("Lever", "same", lever(applyUrl="https://other.test/apply")))
        self.assertIsNone(normalize("Ashby", "same", ashby(applyUrl="http://jobs.ashbyhq.com/x")))

    def test_application_schema_accepts_new_and_existing_sources(self):
        for source in ("Greenhouse", "Adzuna", "Lever", "Ashby"):
            job = JobCreate(company_name="Test", job_title="Developer",
                            source=source, external_id="same:same")
            self.assertEqual(job.source, source)

    async def search(self, responses, title="Python Developer", location="Hyderabad", limit=None):
        calls = []

        def handler(request):
            calls.append(request)
            value = responses[request.url.host]
            if isinstance(value, int):
                return httpx.Response(value)
            return httpx.Response(200, json=value)

        client_type = httpx.AsyncClient
        with patch("app.services.job_boards.httpx.AsyncClient",
                   side_effect=lambda **kw: client_type(transport=httpx.MockTransport(handler), **kw)):
            results = await fetch_jobs(title, location, limit)
        return results, calls

    async def test_combined_search_filters_order_and_cache(self):
        responses = {
            "boards-api.greenhouse.io": {"jobs": [greenhouse()]},
            "api.lever.co": [lever(), lever(), lever("bad", text="Recruiter")],
            "api.ashbyhq.com": {"jobs": [ashby(), ashby("hidden", isListed=False),
                                       ashby("other", location="Delhi", secondaryLocations=[])]},
        }
        jobs, calls = await self.search(responses)
        self.assertEqual([job["source"] for job in jobs], ["Ashby", "Greenhouse", "Lever"])
        self.assertEqual(len(calls), 3)
        self.assertEqual([job["source"] for job in filter_by_freshness(jobs, "1h")], ["Ashby"])
        self.assertEqual(len(filter_jobs(jobs, "entry_level")), 3)
        self.assertTrue(all("Python Developer" in job["job_title"] for job in jobs))
        self.assertTrue(all("Hyderabad" in job["location"] for job in jobs))
        # Different employer providers can have the same board/id pair.
        self.assertEqual(jobs[0]["external_id"], jobs[2]["external_id"])
        self.assertEqual(len(job_cache), 3)
        limited, calls = await self.search(responses, limit=1)
        self.assertEqual(limited, jobs[:1])
        self.assertEqual(calls, [])
        self.assertEqual((await self.search(responses, title="Java"))[0], [])

    async def test_partial_failure_and_malformed_records(self):
        jobs, _ = await self.search({
            "boards-api.greenhouse.io": 503,
            "api.lever.co": 429,
            "api.ashbyhq.com": {"jobs": [None, {}, ashby()]},
        })
        self.assertEqual([job["source"] for job in jobs], ["Ashby"])

    async def test_all_boards_unavailable(self):
        with self.assertRaisesRegex(RuntimeError, "Job boards unavailable"):
            await self.search({
                "boards-api.greenhouse.io": 503, "api.lever.co": 429, "api.ashbyhq.com": 500,
            })
        self.assertFalse(job_cache)

    async def test_empty_board_is_success(self):
        jobs, _ = await self.search({
            "boards-api.greenhouse.io": 503, "api.lever.co": [], "api.ashbyhq.com": 404,
        })
        self.assertEqual(jobs, [])

    async def test_bad_payload_is_not_cached(self):
        async with httpx.AsyncClient(transport=httpx.MockTransport(
                lambda request: httpx.Response(200, json={"jobs": "not a list"}))) as client:
            self.assertIsNone(await read_public(client, "Ashby", "same"))
        self.assertFalse(job_cache)


if __name__ == "__main__":
    unittest.main()
