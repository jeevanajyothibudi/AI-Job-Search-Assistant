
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

    async def test_ashby_publication_and_undated_lever_notifications(self):

        from datetime import timedelta
        from app.services.job_boards import normalize

        now = datetime.now(timezone.utc)
        ashby = normalize("Ashby", "test", {
            "id": "123", "title": "Python Developer",
            "location": "Hyderabad", "isListed": True,
            "publishedAt": (now - timedelta(minutes=10)).isoformat(),
            "jobUrl": "https://jobs.ashbyhq.com/test/123",
            "applyUrl": "https://jobs.ashbyhq.com/test/123/application",
            "descriptionPlain": "Python",
        })
        lever = normalize("Lever", "test", {
            "id": "123", "text": "Python Developer",
            "categories": {"location": "Hyderabad"},
            "createdAt": int(now.timestamp() * 1000),
            "hostedUrl": "https://jobs.lever.co/test/123",
            "descriptionPlain": "Python",
        })
        query = self.db.query.return_value.filter.return_value
        query.first.return_value = SimpleNamespace(skills="Python")
        query.all.return_value = []

        with (
            patch(f"{MODULE}.fetch_jobs", return_value=[ashby, lever, ashby]),
            patch(f"{MODULE}.send_telegram_message", return_value=True) as send,
            patch(f"{MODULE}.save_sent_jobs") as save,
        ):
            result = await notify_user(self.db, self.user)

        self.assertEqual(result["jobs_count"], 1)
        self.assertEqual(save.call_args.args[2], [ashby])
        self.assertIn("jobs.ashbyhq.com", send.await_args.args[1])
        self.assertNotIn("jobs.lever.co", send.await_args.args[1])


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
