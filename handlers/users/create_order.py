import requests
from aiogram import types
from aiogram.dispatcher.filters import Command
from aiogram.types import CallbackQuery, Message, LabeledPrice
from data.config import ADMINS
from keyboards.default.orderkeyboards import number_rus, number

from loader import dp, bot
from states.orderState import RegOrderData
# @dp.shipping_query_handler(state=RegOrderData.pay)
# async def choose_shipping(query: types.ShippingQuery):
#     if query.shipping_address.country_code != "UZ":
#         await bot.answer_shipping_query(shipping_query_id=query.id,
#                                         ok=False,
#                                         error_message="Chet elga yetkazib bera olmaymiz")
#     elif query.shipping_address.city.lower() == "tashkent":
#         await bot.answer_shipping_query(shipping_query_id=query.id,
#                                         shipping_options=[REGULAR_SHIPPING, PICKUP_SHIPPING],
#                                         ok=True)
#     else:
#         await bot.answer_shipping_query(shipping_query_id=query.id,
#                                         shipping_options=[REGULAR_SHIPPING],
#                                         ok=True)
#
@dp.pre_checkout_query_handler()
async def process_pre_checkout_query(pre_checkout_query: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_query_id=pre_checkout_query.id,
                                        ok=True)
    # lang = users[message.from_user.id].get('lang', '-')
    # if lang == 'rus':
    #     await message.answer('Отправьте или введите свой номер телефона Пример: +998991234567',
    #                          reply_markup=number_rus)
    # else:
    #     await message.answer('Telefon raqamingizni yuboring yoki kiriting Misol: +998991234567',
    #                          reply_markup=number)
    # await RegOrderData.number.set()
    await bot.send_message(chat_id=pre_checkout_query.from_user.id,
                           text="Xaridingiz uchun rahmat!")
    await bot.send_message(chat_id=ADMINS[0],
                           text=f"Quyidagi mahsulot sotildi: {pre_checkout_query.invoice_payload}\n"
                                f"ID: {pre_checkout_query.id}\n"
                                f"Telegram user: {pre_checkout_query.from_user.first_name}\n"
                                f"Xaridor: {pre_checkout_query.order_info.name}, tel: {pre_checkout_query.order_info.phone_number}")
