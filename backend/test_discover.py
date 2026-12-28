from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.api.deps import get_current_user, get_db


client = TestClient(app)

mock_jobs = [
    {
        "external_id": "test-1",
        "job_title": "Python Developer Fresher",
        "company_name": "Test Company",
        "location": "Hyderabad",
        "job_description": "Python, FastAPI, SQL and Docker",
        "source": "Greenhouse"
    },
    {
        "external_id": "test-2",
        "job_title": "Senior Java Developer",
        "company_name": "Test Company",
        "location": "Hyderabad",
        "job_description": "Java and Spring Boot",
        "source": "Greenhouse"
    }
]

mock_db = MagicMock()

mock_resume = SimpleNamespace(
    skills="Python,FastAPI,SQL"
)

mock_db.query.return_value.filter.return_value.first.return_value = (
    mock_resume
)

app.dependency_overrides[get_current_user] = (
    lambda: SimpleNamespace(id=1)
)

app.dependency_overrides[get_db] = lambda: mock_db


try:
    with patch(
        "app.api.discover.fetch_jobs",
        new_callable=AsyncMock
    ) as mock_fetch:

        mock_fetch.return_value = mock_jobs

        response = client.get(
            "/discover/jobs",
            params={
                "title": "Python Developer",
                "location": "Hyderabad",
                "limit": 10,
                "experience_level": "entry_level"
            }
        )

        assert response.status_code == 200

        data = response.json()

        assert data["total_fetched"] == 2
        assert data["count"] == 1
        assert data["has_resume"] is True

        job = data["jobs"][0]

        assert job["match_score"] == 75
        assert set(job["matched_skills"]) == {
            "Python", "FastAPI", "SQL"
        }
        assert job["missing_skills"] == ["Docker"]

        print("PASS: Experience filtering")
        print("PASS: Resume detection")
        print("PASS: Match score = 75%")
        print("PASS: Matched skills")
        print("PASS: Missing skills")

        # Test user without a resume
        mock_db.query.return_value.filter.return_value.first.return_value = None

        response = client.get(
            "/discover/jobs",
            params={"title": "Python Developer"}
        )

        assert response.status_code == 200

        data = response.json()

        assert data["has_resume"] is False
        assert data["jobs"][0]["match_score"] is None

        print("PASS: User without resume")

        print("\nALL TESTS PASSED")

finally:
    app.dependency_overrides.pop(get_current_user, None)
    app.dependency_overrides.pop(get_db, None)