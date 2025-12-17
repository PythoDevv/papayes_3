from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

keyboard = []
keyboard_2 = []
keyboard_3 = []

for i in range(1, 10):
    if i == 1 or i == 2 or i == 3:
        keyboard.append(
            KeyboardButton(text=f'{i}')
        )
    elif i == 4 or i == 5 or i == 6:
        keyboard_2.append(
            KeyboardButton(text=f'{i}')
        )
    elif i == 7 or i == 8 or i == 9:
        keyboard_3.append(
            KeyboardButton(text=f'{i}')
        )

mah_miqdori_uz = ReplyKeyboardMarkup(
    keyboard=[
        keyboard,
        keyboard_2,
        keyboard_3,
        [
            KeyboardButton(text='🏠 Bosh menyu'),
            KeyboardButton(text='⬅️ Orqaga')
        ]
    ],
    resize_keyboard=True,
    row_width=2

)
lang_uz = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='🇺🇿 Tilni o\'zgartirish')],
        [KeyboardButton(text='⬅️  Orqaga')]
    ],
    resize_keyboard=True,
    row_width=2

)
lang_ru = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='🇷🇺 Выберите язык')],
        [KeyboardButton(text='⬅️  Назад')]
    ],
    resize_keyboard=True,
    row_width=2
)
choise_lang = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='🇺🇿 O\'zbek')],
        [KeyboardButton(text='🇷🇺 Русский')]
    ],
    resize_keyboard=True,
    row_width=2
)
mah_miqdori_ru = ReplyKeyboardMarkup(
    keyboard=[
        keyboard,
        keyboard_2,
        keyboard_3,
        [
            KeyboardButton(text='🏠 Главное меню'),
            KeyboardButton(text='⬅️ Назад')
        ]
    ],
    resize_keyboard=True,
    row_width=2

)

bosh_ru = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text='⬅️  Главное меню'),
        ]
    ],
    resize_keyboard=True,

)

bosh_uz = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text='⬅  Bosh Menu'),
        ]
    ],
    resize_keyboard=True,

)

mah_miqdori_rus = ReplyKeyboardMarkup(
    keyboard=[
        keyboard,
        keyboard_2,
        keyboard_3,
        [
            KeyboardButton(text='⬅️ Назад'),
            KeyboardButton(text='🏠 Главное меню')
        ]
    ],
    resize_keyboard=True,
    row_width=2

)

# from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


#
# from app import i18n
#
#
#
#
# _ = i18n.lazy_gettext
# keyboard = []
# keyboard_2 = []
# keyboard_3 = []
#
# for i in range(1, 10):
#     if i == 1 or i == 2 or i == 3:
#         keyboard.append(
#             KeyboardButton(text=f'{i}')
#         )
#     elif i == 4 or i == 5 or i == 6:
#         keyboard_2.append(
#             KeyboardButton(text=f'{i}')
#         )
#     elif i == 7 or i == 8 or i == 9:
#         keyboard_3.append(
#             KeyboardButton(text=f'{i}')
#         )
# mah_miqdori = ReplyKeyboardMarkup(
#     keyboard=[
#         keyboard,
#         keyboard_2,
#         keyboard_3,
#         [
#             KeyboardButton(text=_('🛒 Korzina')),
#             KeyboardButton(text=_('🏠 Bosh menyu'))
#         ]
#     ],
#     resize_keyboard=True,
#     row_width=2
#
# )
