from telegram.ext import CallbackQueryHandler, CommandHandler

from telegram_bot.dispatcher import get_application


def test_get_application_registers_handlers(sqlite_env):
    application = get_application("123456:dummy-token", {1})

    handlers = [h for group in application.handlers.values() for h in group]
    commands = {c for h in handlers if isinstance(h, CommandHandler) for c in h.commands}
    assert commands == {"balance", "json", "pay"}
    assert any(isinstance(h, CallbackQueryHandler) for h in handlers)
    assert "coupon_provider" in application.bot_data
