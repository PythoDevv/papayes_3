from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
menu = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='🍔 Buyurtma berish')
            ],
            [
                KeyboardButton(text='🛒 Korzina'),
                KeyboardButton(text='📦 Buyurtmalarim'),
            ],
            [
                KeyboardButton(text='⚙ Sozlamalar'),
                KeyboardButton(text='ℹ️ Biz haqimizda')
            ]
        ],
        resize_keyboard=True
    )

menu_rus = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='🍔 Заказать')
            ],
            [
                KeyboardButton(text='🛒 Корзина'),
                KeyboardButton(text='📦 Мои заказы'),
            ],
            [
                KeyboardButton(text='⚙ Настройки'),
                KeyboardButton(text='ℹ️ О нас'),

            ]
        ],
        resize_keyboard=True
    )


# from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
#
# from appp import i18nn
#
# _ = i18nn.lazy_gettext
# menu = ReplyKeyboardMarkup(
#     keyboard=[
#         [
#             KeyboardButton(text=_('🍔 Menu'))
#         ],
#         [
#             KeyboardButton(text=_('🛒 Korzina')),
#             KeyboardButton(text=_('📦 Buyurtmalarim')),
#         ],
#         [
#             KeyboardButton(text=_('👨🏻‍💻 Admin')),
#             KeyboardButton(text=_('⚙ Sozlamalar'))
#         ]
#     ],
#     resize_keyboard=True
# )
#
# location = ReplyKeyboardMarkup(
#     keyboard=[
#         [
#             KeyboardButton(text=_('📍Lokatsiya yuborish'), request_location=True)
#         ],
#         [
#             KeyboardButton(text=_('⬅ Orqaga'))
#         ],
#     ],
#     resize_keyboard=True
# )
#
# settings = ReplyKeyboardMarkup(
#     keyboard=[
#         [
#             KeyboardButton(text=_('⬅ Orqaga'))
#         ]
#     ],
#     resize_keyboard=True
# )
#
# bosh = ReplyKeyboardMarkup(
#     keyboard=[
#         [
#             KeyboardButton(text=_('⬅ Bosh Menu'))
#         ]
#     ],
#     resize_keyboard=True
# )
