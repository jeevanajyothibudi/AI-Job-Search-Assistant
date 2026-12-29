import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import httpx

from app.core.config import settings
from app.schemas.job import JobCreate
from app.services import remote_jobs as remote
from app.services.job_boards import fetch_jobs
from app.services.job_cache import job_cache
from app.services.job_filter import filter_by_freshness, filter_jobs

NOW = datetime.now(timezone.utc)


def jobicy(uid="101", **kw):
    return {
        "id": uid, "jobTitle": "Software Engineer",
        "companyName": "Example", "url": f"https://jobicy.com/jobs/{uid}",
        "jobGeo": "APAC, USA", "jobLevelSlugs": ["junior"],
        "jobExcerpt": "An engineering role",
        "jobDescription": "<p>Python, SQL, FastAPI &amp; Docker</p>",
        "pubDate": (NOW - timedelta(hours=5)).isoformat(),
        "expiryDate": (NOW + timedelta(days=10)).isoformat(),
        **kw,
    }


def himalayas(uid="engineer", **kw):
    return {
        "title": "Software Engineer", "companyName": "Example",
        "guid": f"https://himalayas.app/companies/test/jobs/{uid}",
        "applicationLink": f"https://himalayas.app/companies/test/jobs/{uid}?utm_source=api",
        "locationRestrictions": ["India"], "timezoneRestrictions": [5.5],
        "excerpt": "An engineering role", "description": "<p>Python and SQL</p>",
        "seniority": ["Entry-level"], "pubDate": NOW.timestamp(),
        "expiryDate": (NOW + timedelta(days=10)).timestamp(),
        **kw,
    }


class RemoteJobsTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        job_cache.clear()
        self.addCleanup(job_cache.clear)
        self.state = patch.multiple(
            remote, _jobicy_jobs=None, _jobicy_refresh_after=0.0, _himalayas_retry_after=0.0
        )
        self.state.start()
        self.addCleanup(self.state.stop)
        self.config = patch.multiple(
            settings, JOBICY_ENABLED=True, HIMALAYAS_ENABLED=True, HIMALAYAS_API_KEY="",
            GREENHOUSE_BOARDS="same", LEVER_BOARDS="", ASHBY_BOARDS=""
        )
        self.config.start()
        self.addCleanup(self.config.stop)

    def test_jobicy_normalization(self):
        job = remote.normalize_jobicy(jobicy())
        self.assertEqual(job["source"], "Jobicy")
        self.assertEqual(job["external_id"], "101")
        self.assertEqual(job["job_url"], jobicy()["url"])
        self.assertIn("APAC", job["location"])
        self.assertIn("Docker", job["_match_description"])
        self.assertNotIn("Docker", job["job_description"])
        self.assertEqual(filter_jobs([job], "entry_level")[0]["experience_level"], "entry_level")
        self.assertEqual(filter_by_freshness([job], "24h"), [job])
        self.assertEqual(filter_by_freshness([job], "1h"), [])

    def test_jobicy_region_expiry_link_validation(self):
        self.assertIsNone(remote.normalize_jobicy(jobicy(jobGeo="USA")))
        self.assertIsNone(remote.normalize_jobicy(jobicy(expiryDate=(NOW - timedelta(days=1)).isoformat())))
        self.assertIsNone(remote.normalize_jobicy(jobicy(url="https://example.com/job")))
        self.assertIsNotNone(remote.normalize_jobicy(jobicy(jobGeo="Anywhere", expiryDate=None)))

    def test_himalayas_eligibility_dates_and_original_application_link(self):
        job = remote.normalize_himalayas(himalayas())
        self.assertIsNone(job["posted_at"])
        self.assertIsNotNone(job["updated_at"])
        self.assertEqual(job["job_url"], himalayas()["applicationLink"])
        self.assertEqual(job["external_id"], remote.normalize_himalayas(himalayas())["external_id"])
        self.assertEqual(filter_by_freshness([job], "7d"), [])
        self.assertIsNone(remote.normalize_himalayas(himalayas(locationRestrictions=["United States"])))
        self.assertIsNone(remote.normalize_himalayas(himalayas(timezoneRestrictions=[-5])))
        self.assertIsNone(remote.normalize_himalayas(himalayas(expiryDate=NOW.timestamp()-1)))
        self.assertIsNone(remote.normalize_himalayas(himalayas(locationRestrictions=None)))
        self.assertIsNotNone(remote.normalize_himalayas(himalayas(locationRestrictions=[], timezoneRestrictions=[])))

    def test_saved_source_validation(self):
        for source in ("Jobicy", "Himalayas"):
            job = JobCreate(company_name="Example", job_title="Engineer",
                            external_id="remote-1", source=source)
            self.assertEqual(job.source, source)

    async def test_jobicy_pagination_and_hourly_cache(self):
        calls = []
        def handler(request):
            calls.append(request)
            self.assertEqual(request.url.host, "jobicy.com")
            self.assertEqual(request.url.params["geo"], "apac,anywhere")
            self.assertNotIn("authorization", request.headers)
            if "cursor" not in request.url.params:
                return httpx.Response(200, json={"jobs": [jobicy(), jobicy(jobGeo="USA")],
                                                  "hasMore": True, "nextCursor": "opaque"})
            self.assertEqual(request.url.params["cursor"], "opaque")
            return httpx.Response(200, json={"jobs": [jobicy(), jobicy("102")], "hasMore": False})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            first, second = await remote.fetch_jobicy(client), await remote.fetch_jobicy(client)
        self.assertEqual(len(first), 2)
        self.assertEqual(first, second)
        self.assertEqual(len(calls), 2)

    async def test_jobicy_failure_does_not_trigger_request_storm(self):
        calls = []
        def handler(request):
            calls.append(request)
            return httpx.Response(429, headers={"Retry-After": "7200"})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            self.assertIsNone(await remote.fetch_jobicy(client))
            self.assertIsNone(await remote.fetch_jobicy(client))
        self.assertEqual(len(calls), 1)
        self.assertGreater(remote._jobicy_refresh_after - remote.monotonic(), 7100)

    async def test_himalayas_query_cache_and_pagination(self):
        calls = []
        def handler(request):
            calls.append(request)
            self.assertEqual(request.url.host, "himalayas.app")
            self.assertEqual(request.url.params["country"], "IN")
            self.assertEqual(request.url.params["q"], "Software Engineer")
            self.assertEqual(request.headers["Authorization"], "Bearer test-key")
            page = request.url.params["page"]
            if page == "1":
                return httpx.Response(200, json={"jobs": [himalayas(str(i)) for i in range(20)]})
            self.assertEqual(page, "2")
            return httpx.Response(200, json={"jobs": [
                himalayas("20"), himalayas("expired", expiryDate=NOW.timestamp()-1)
            ]})
        with patch.object(settings, "HIMALAYAS_API_KEY", "test-key"):
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                first = await remote.fetch_himalayas(client, "Software Engineer")
                second = await remote.fetch_himalayas(client, "software engineer")
        self.assertEqual(len(first), 21)
        self.assertEqual(first, second)
        self.assertEqual(len(calls), 2)

    async def test_himalayas_429_cooldown(self):
        calls = []
        def handler(request):
            calls.append(request)
            return httpx.Response(429, headers={"Retry-After": "900"})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            self.assertIsNone(await remote.fetch_himalayas(client, "Engineer"))
            self.assertIsNone(await remote.fetch_himalayas(client, "Developer"))
        self.assertEqual(len(calls), 1)

    async def test_combined_remote_search_and_local_search(self):
        calls = []
        def handler(request):
            calls.append(request.url.host)
            if request.url.host == "jobicy.com":
                return httpx.Response(200, json={"jobs": [jobicy()], "hasMore": False})
            if request.url.host == "himalayas.app":
                return httpx.Response(200, json={"jobs": [himalayas()]})
            return httpx.Response(200, json={"jobs": [
                {"id": 10, "title": "Software Engineer", "location": {"name": "Hyderabad"},
                 "first_published": (NOW - timedelta(minutes=15)).isoformat(),
                 "absolute_url": "https://job-boards.greenhouse.io/same/jobs/10"}
            ]})
        client_type = httpx.AsyncClient
        with patch("app.services.job_boards.httpx.AsyncClient",
                   side_effect=lambda **kw: client_type(transport=httpx.MockTransport(handler), **kw)):
            local = await fetch_jobs("Software Engineer", "Hyderabad")
            self.assertEqual([job["source"] for job in local], ["Greenhouse"])
            self.assertEqual(calls, ["boards-api.greenhouse.io"])
            remote_results = await fetch_jobs("Software Engineer", "Remote India")
            self.assertEqual([job["source"] for job in remote_results], ["Jobicy", "Himalayas"])
            both = await fetch_jobs("Software Engineer", "")
            self.assertEqual([job["source"] for job in both], ["Greenhouse", "Jobicy", "Himalayas"])
            worker = await fetch_jobs("Software Engineer", "", include_remote=False)
            self.assertEqual([job["source"] for job in worker], ["Greenhouse"])

    def test_discover_response_uses_full_text_for_match_but_returns_excerpt(self):
        from types import SimpleNamespace
        from unittest.mock import MagicMock
        from fastapi.testclient import TestClient
        from app.main import app
        from app.api.deps import get_current_user, get_db

        job = remote.normalize_jobicy(jobicy())
        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = SimpleNamespace(
            skills="Python,SQL,FastAPI,Docker"
        )
        previous = dict(app.dependency_overrides)
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1)
        app.dependency_overrides[get_db] = lambda: db
        try:
            with patch("app.api.discover.fetch_jobs", return_value=[job]) as fetch:
                response = TestClient(app).get(
                    "/discover/jobs",
                    params={"title": "Software Engineer", "location": "Remote India",
                            "freshness": "all", "experience_level": "entry_level"},
                )
            self.assertEqual(response.status_code, 200)
            fetch.assert_awaited_once_with(title="Software Engineer", location="Remote India")
            result = response.json()["jobs"][0]
            self.assertNotIn("_match_description", result)
            self.assertEqual(result["job_description"], "An engineering role")
            self.assertEqual(result["match_score"], 100)
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(previous)

    async def test_remote_provider_failure_keeps_other_results(self):
        def handler(request):
            if request.url.host == "jobicy.com":
                return httpx.Response(503)
            return httpx.Response(200, json={"jobs": [himalayas()]})
        with patch.object(settings, "GREENHOUSE_BOARDS", ""):
            client_type = httpx.AsyncClient
            with patch("app.services.job_boards.httpx.AsyncClient",
                       side_effect=lambda **kw: client_type(transport=httpx.MockTransport(handler), **kw)):
                jobs = await fetch_jobs("Software Engineer", "Remote India")
        self.assertEqual([job["source"] for job in jobs], ["Himalayas"])


if __name__ == "__main__":
    unittest.main()
