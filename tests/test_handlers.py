from io import BytesIO
from unittest.mock import AsyncMock, MagicMock, patch

from telegram.error import RetryAfter

from telegram_bot.handlers import pay_command


async def test_pay_handles_retry_after():
    coupon_id = "12345678901234567890"
    provider = MagicMock()
    provider.get_coupons.return_value = (0.0, [(coupon_id, BytesIO(b"png"))])

    update = MagicMock()
    update.effective_user.id = 1
    update.effective_chat.id = 2
    update.message.message_id = 3
    update.message.reply_text = AsyncMock()
    context = MagicMock()
    context.args = ["50"]
    context.application.bot_data = {"coupon_provider": provider}

    issue = AsyncMock(side_effect=[RetryAfter(1), 42])
    with patch("telegram_bot.handlers.issue_single_coupon", issue), \
            patch("telegram_bot.handlers.issue_coupons_summary", AsyncMock()) as summary, \
            patch("telegram_bot.handlers.asyncio.sleep", AsyncMock()) as sleep:
        await pay_command(update, context)

    assert issue.await_count == 2
    sleep.assert_awaited_once_with(1)
    provider.set_coupon_processing_id.assert_called_once_with(coupon_id, 42)
    summary.assert_awaited_once()
    provider.reject_coupons.assert_not_called()
