from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.api.deps import get_current_user

client = TestClient(app)

sample_jobs = [
    {
        "job_title": "Java Developer Fresher",
        "job_description": "Fresh graduates welcome."
    },
    {
        "job_title": "Senior Java Developer",
        "job_description": "5 years of experience."
    }
]

app.dependency_overrides[get_current_user] = lambda: object()

try:
    with patch(
        "app.api.discover.fetch_jobs",
        new_callable=AsyncMock
    ) as mock_fetch:

        mock_fetch.return_value = sample_jobs

        response = client.get(
            "/discover/jobs",
            params={
                "title": "Java Developer",
                "location": "Hyderabad",
                "limit": 5,
                "experience_level": "entry_level"
            }
        )

        print("Status:", response.status_code)
        print("Response:", response.json())

        assert response.status_code == 200
        assert response.json()["total_fetched"] == 2
        assert response.json()["count"] == 1

        assert (
            response.json()["jobs"][0]["experience_level"]
            == "entry_level"
        )

        print("\nALL TESTS PASSED!")

finally:
    app.dependency_overrides.pop(get_current_user, None)