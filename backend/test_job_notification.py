
import unittest

from types import SimpleNamespace
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.job_notification_service import notify_user


MODULE = "app.services.job_notification_service"


class TestJobNotification(unittest.IsolatedAsyncioTestCase):

    def setUp(self):

        self.db = MagicMock()

        self.user = SimpleNamespace(
            id=1,
            full_name="Test User",
            telegram_enabled=True,
            telegram_chat_id=123456789,
            preferred_job_title="Python Developer",
            preferred_job_location="Hyderabad"
        )

        self.jobs = [
            {
                "external_id": "101",
                "source": "Greenhouse",
                "job_title": "Python Developer",
                "company_name": "Test Company",
                "location": "Hyderabad",
                "posted_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }
        ]

    async def test_successful_notification(self):

        with (
            patch(
                f"{MODULE}.fetch_jobs",
                new_callable=AsyncMock,
                return_value=self.jobs
            ),
            patch(
                f"{MODULE}.get_new_jobs",
                return_value=self.jobs
            ),
            patch(
                f"{MODULE}.send_telegram_message",
                new_callable=AsyncMock,
                return_value=True
            ) as send,
            patch(f"{MODULE}.save_sent_jobs") as save
        ):

            result = await notify_user(self.db, self.user)

            self.assertEqual(result["status"], "sent")
            self.assertEqual(result["jobs_count"], 1)

            send.assert_awaited_once()
            save.assert_called_once()

    async def test_no_new_jobs(self):

        with (
            patch(
                f"{MODULE}.fetch_jobs",
                new_callable=AsyncMock,
                return_value=self.jobs
            ),
            patch(
                f"{MODULE}.get_new_jobs",
                return_value=[]
            ),
            patch(
                f"{MODULE}.send_telegram_message",
                new_callable=AsyncMock
            ) as send
        ):

            result = await notify_user(self.db, self.user)

            self.assertEqual(result["status"], "no_new_jobs")
            send.assert_not_awaited()

    async def test_failed_notification(self):

        with (
            patch(
                f"{MODULE}.fetch_jobs",
                new_callable=AsyncMock,
                return_value=self.jobs
            ),
            patch(
                f"{MODULE}.get_new_jobs",
                return_value=self.jobs
            ),
            patch(
                f"{MODULE}.send_telegram_message",
                new_callable=AsyncMock,
                return_value=False
            ),
            patch(f"{MODULE}.save_sent_jobs") as save
        ):

            result = await notify_user(self.db, self.user)

            self.assertEqual(result["status"], "failed")
            save.assert_not_called()

    async def test_disabled_user(self):

        self.user.telegram_enabled = False

        with patch(
            f"{MODULE}.fetch_jobs",
            new_callable=AsyncMock
        ) as fetch:

            result = await notify_user(self.db, self.user)

            self.assertEqual(result["status"], "skipped")
            fetch.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
