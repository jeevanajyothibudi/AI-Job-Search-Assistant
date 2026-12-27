
import unittest

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, AsyncMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.auth import router, get_db
from app.core.rate_limiter import limiter
from app.models.user import User

from app.services.password_reset_service import (
    generate_reset_token,
    hash_reset_token,
)

from app.services.password_reset_delivery import (
    deliver_password_reset_email,
)


class TestExpiredResetToken(unittest.TestCase):

    def test_expired_token_rejected(self):

        token = generate_reset_token()

        user = User(
            full_name="Test User",
            email="test@example.com",
            password="original-password-hash",
            token_version=0,
            password_reset_token_hash=hash_reset_token(token),
            password_reset_expires_at=(
                datetime.now(timezone.utc)
                - timedelta(minutes=1)
            ),
        )

        db = MagicMock()

        db.query.return_value.filter.return_value \
            .with_for_update.return_value.first.return_value = user

        app = FastAPI()
        app.state.limiter = limiter
        app.include_router(router)

        app.dependency_overrides[get_db] = lambda: db

        with TestClient(app) as client:
            response = client.post(
                "/auth/reset-password",
                json={
                    "token": token,
                    "new_password": "NewTestPassword123!"
                },
            )

        self.assertEqual(response.status_code, 400)

        self.assertEqual(
            response.json()["detail"],
            "Invalid or expired reset token"
        )

        self.assertEqual(
            user.password,
            "original-password-hash"
        )

        self.assertEqual(user.token_version, 0)

        db.commit.assert_not_called()


class TestResetTokenCleanup(
    unittest.IsolatedAsyncioTestCase
):

    def setUp(self):

        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

        User.__table__.create(self.engine)

        self.Session = sessionmaker(
            bind=self.engine
        )

        self.token = generate_reset_token()

        with self.Session() as db:

            user = User(
                full_name="Test User",
                email="test@example.com",
                password="test-password-hash",
                token_version=0,
                telegram_enabled=False,
                password_reset_token_hash=(
                    hash_reset_token(self.token)
                ),
                password_reset_expires_at=(
                    datetime.now(timezone.utc)
                    + timedelta(minutes=15)
                ),
            )

            db.add(user)
            db.commit()

    def tearDown(self):
        self.engine.dispose()

    async def test_failed_delivery_clears_token(self):

        with patch(
            "app.services.password_reset_delivery.SessionLocal",
            self.Session
        ), patch(
            "app.services.password_reset_delivery.send_password_reset_email",
            new_callable=AsyncMock,
            return_value=False
        ):

            await deliver_password_reset_email(
                "test@example.com",
                self.token
            )

        with self.Session() as db:

            user = db.query(User).first()

            self.assertIsNone(
                user.password_reset_token_hash
            )

            self.assertIsNone(
                user.password_reset_expires_at
            )

            self.assertEqual(user.token_version, 0)

    async def test_old_failure_preserves_new_token(self):

        new_token = generate_reset_token()
        new_hash = hash_reset_token(new_token)

        with self.Session() as db:

            user = db.query(User).first()
            user.password_reset_token_hash = new_hash
            db.commit()

        with patch(
            "app.services.password_reset_delivery.SessionLocal",
            self.Session
        ), patch(
            "app.services.password_reset_delivery.send_password_reset_email",
            new_callable=AsyncMock,
            return_value=False
        ):

            await deliver_password_reset_email(
                "test@example.com",
                self.token
            )

        with self.Session() as db:

            user = db.query(User).first()

            self.assertEqual(
                user.password_reset_token_hash,
                new_hash
            )

            self.assertIsNotNone(
                user.password_reset_expires_at
            )


if __name__ == "__main__":
    unittest.main()
