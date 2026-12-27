
import unittest
from unittest.mock import patch, AsyncMock

from app.services.password_reset_delivery import (
    deliver_password_reset_email
)

from app.services.password_reset_service import (
    hash_reset_token
)


class TestPasswordResetDelivery(
    unittest.IsolatedAsyncioTestCase
):

    @patch(
        "app.services.password_reset_delivery.clear_failed_reset_token"
    )
    @patch(
        "app.services.password_reset_delivery.send_password_reset_email",
        new_callable=AsyncMock
    )
    async def test_successful_delivery(
        self, mock_send, mock_clear
    ):
        mock_send.return_value = True

        await deliver_password_reset_email(
            "test@example.com",
            "test-token"
        )

        mock_send.assert_awaited_once()
        mock_clear.assert_not_called()


    @patch(
        "app.services.password_reset_delivery.clear_failed_reset_token"
    )
    @patch(
        "app.services.password_reset_delivery.send_password_reset_email",
        new_callable=AsyncMock
    )
    async def test_failed_delivery(
        self, mock_send, mock_clear
    ):
        mock_send.return_value = False

        await deliver_password_reset_email(
            "test@example.com",
            "test-token"
        )

        mock_clear.assert_called_once_with(
            hash_reset_token("test-token")
        )


    @patch(
        "app.services.password_reset_delivery.clear_failed_reset_token"
    )
    @patch(
        "app.services.password_reset_delivery.send_password_reset_email",
        new_callable=AsyncMock
    )
    async def test_delivery_exception(
        self, mock_send, mock_clear
    ):
        mock_send.side_effect = RuntimeError(
            "Simulated email failure"
        )

        await deliver_password_reset_email(
            "test@example.com",
            "test-token"
        )

        mock_clear.assert_called_once_with(
            hash_reset_token("test-token")
        )


if __name__ == "__main__":
    unittest.main()
