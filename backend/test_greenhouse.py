import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.greenhouse import normalize
from app.services.job_notification_service import notify_user


class GreenhouseTest(unittest.IsolatedAsyncioTestCase):
    async def test_digest_uses_publication_time_and_deduplicates(self):
        now = datetime.now(timezone.utc)
        def job(number, age):
            return normalize("test", {
                "id": number, "title": "Developer", "content": "&lt;p&gt;Python SQL Java Docker&lt;/p&gt;",
                "absolute_url": f"https://job-boards.greenhouse.io/test/jobs/{number}",
                "updated_at": now.isoformat(),
                "first_published": (now - timedelta(minutes=age)).isoformat(),
            })

        user = SimpleNamespace(id=1, telegram_enabled=True, telegram_chat_id=123,
                               preferred_job_title="Developer", preferred_job_location="", full_name="Test")
        db = MagicMock()
        query = db.query.return_value.filter.return_value
        query.first.return_value = SimpleNamespace(skills="Python, SQL, Java")
        query.all.return_value = [("Greenhouse", "test:3")]
        module = "app.services.job_notification_service."
        with (
            patch(module + "fetch_jobs", return_value=[job(1, 10), job(1, 10), job(2, 61), job(3, 4), job(4, -5)]),
            patch(module + "send_telegram_message", new_callable=AsyncMock, return_value=True) as send,
            patch(module + "save_sent_jobs") as save,
        ):
            result = await notify_user(db, user)
            self.assertEqual(result, {"status": "sent", "jobs_count": 1, "matched_count": 1})
            self.assertIn("75%", send.await_args.args[1])
            self.assertEqual(save.call_args.args[2][0]["external_id"], "test:1")
