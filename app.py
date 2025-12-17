from pathlib import Path

from aiogram import executor, types
import logging

from loader import dp, bot
import middlewares, filters, handlers
from utils.notify_admins import on_startup_notify
from utils.set_bot_commands import set_default_commands
from aiogram.utils.executor import start_webhook
from aiogram.contrib.middlewares.i18n import I18nMiddleware
# from handlers.users.start import users
# I18N_DOMAIN = 'mybot'
#
# BASE_DIR = Path(__file__).parent
# LOCALES_DIR = BASE_DIR / 'locales'
# i18n = I18nMiddleware(I18N_DOMAIN, LOCALES_DIR)



async def on_startup(dispatcher):
    # Birlamchi komandalar (/star va /help)
    await set_default_commands(dispatcher)

    # Bot ishga tushg/ani haqida adminga xabar berish
    await on_startup_notify(dispatcher)


if __name__ == '__main__':
    executor.start_polling(dp, on_startup=on_startup)
#
