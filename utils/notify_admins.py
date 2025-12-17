import logging
import time

import requests
from aiogram import Dispatcher

from data.config import ADMINS


async def on_startup_notify(dp: Dispatcher):
    pass
    # for admin in ADMINS:
    #     try:
    #         await dp.bot.send_message(admin, "Admin Bot qayta ishga tushdi")
    #         time.sleep(1)
    #     except Exception as err:
    #         pass
    # data = requests.get(f'http://213.136.69.4:8000/user/').json()
    # for user in data:
    #     try:
    #         await dp.bot.send_message(user['tg_id'], "Bot qayta ishga tushdi iltimos /start ni "
    #                                                  "bosing aks holda bot to\'liq ishlamaydi\n\n"
    #                                                  "Пожалуйста, перезапустите бота нажмите "
    #                                                  "/start, иначе бот не будет работать полностью")
    #         time.sleep(1)
    #
    #     except Exception as err:
    #         logging.exception(err)
