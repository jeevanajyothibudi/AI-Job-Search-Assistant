import unittest

import pymupdf
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.deps import get_current_user, get_db
from app.core.database import Base
from app.main import app
from app.models.user import User


class ProfileTest(unittest.TestCase):
    def test_profile_pdf_and_user_isolation(self):
        engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
        Base.metadata.create_all(engine)
        with Session(engine) as db, TestClient(app) as client:
            users = [User(full_name="Test User", email=f"test{i}@example.com", password="unused") for i in range(2)]
            db.add_all(users)
            db.commit()
            app.dependency_overrides[get_db] = lambda: db
            app.dependency_overrides[get_current_user] = lambda: users[0]
            self.addCleanup(app.dependency_overrides.pop, get_db)
            self.addCleanup(app.dependency_overrides.pop, get_current_user)
            data = {"first_name": "Applicant", "email": "apply@example.com"}
            self.assertEqual(client.put("/profile", json=data).status_code, 204)
            self.assertEqual(client.put("/profile", json={**data, "us_authorized": "Maybe"}).status_code, 422)
            answers = {"city": "Example City", "notice_days": "0", "experience_years": "0",
                       "phone_country": "India", "us_authorized": "No", "india_authorized": "Yes"}
            self.assertEqual(client.put("/profile", json={**data, **answers}).status_code, 204)
            saved = client.get("/profile").json()["details"]
            for key, value in answers.items():
                self.assertEqual(saved[key], value)
            self.assertEqual(saved["us_sponsorship"], "")
            with pymupdf.open() as doc:
                doc.new_page().insert_text((50, 50), "Python SQL")
                pdf = doc.tobytes()
            result = client.post("/resume/upload", files={"file": ("cv.pdf", pdf, "application/pdf")})
            self.assertEqual(result.status_code, 200, result.text)
            self.assertEqual(client.get("/profile/resume").content, pdf)
            self.assertEqual(client.get("/profile").json()["details"]["email"], data["email"])
            app.dependency_overrides[get_current_user] = lambda: users[1]
            self.assertFalse(client.get("/profile").json()["saved"])
            self.assertEqual(client.get("/profile/resume").status_code, 404)
