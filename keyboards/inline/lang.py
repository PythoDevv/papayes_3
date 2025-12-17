from aiogram import types

langs = types.InlineKeyboardMarkup(one_time_keyboard=True)
langs.add(types.InlineKeyboardButton('🇺🇿 O\'zbek', callback_data='🇺🇿 O\'zbek'),
         types.InlineKeyboardButton('🇷🇺 Русский', callback_data='🇷🇺 Русский'))
