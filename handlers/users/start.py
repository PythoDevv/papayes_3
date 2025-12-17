import requests
import json
from datetime import datetime
import pytz
from aiogram import types
import asyncio
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove, ReplyKeyboardMarkup, KeyboardButton, InputFile, \
    ParseMode, LabeledPrice, ContentTypes
from keyboards.default.mahsulotSoni import bosh_ru, bosh_uz, lang_ru, lang_uz, choise_lang
from keyboards.default.newkeyboards import menu, menu_rus
from keyboards.default.orderkeyboards import ordbut, delevery, checkbutton, comback, location, number, \
    ordbut_rus, number_rus, delevery_rus, checkbutton_rus, location_rus, comback_rus, but_rus, but_uzb
from keyboards.inline.admin import adminbut
from keyboards.inline.lang import langs
from keyboards.inline.mycallbak import ordcallback
from keyboards.inline.utils import my_callback
from data.config import ADMINS
from data.config import ADMINS2
from loader import dp, bot
from save import save_user, Create_order
from states.orderState import OrderData, RegOrderData, LangState
from states.rek import RekData
from utils.location import get_address_from_coords
from utils.misc.product import Product
from loader import db

users = dict()


@dp.message_handler(Command('start'))
async def show_menu1(message: Message):
    users[message.from_user.id] = dict()
    await dp.bot.send_message(message.chat.id, "Welcome to Papayes", reply_markup=ReplyKeyboardRemove())
    await dp.bot.send_message(message.chat.id, "Tilni tanlang | Выберите язык", reply_markup=langs)
    # await db.add_user(tg_id=message.from_user.id,
    #                   first_name=message.from_user.username)

    if save_user(message) == 201:
        join = datetime.now(pytz.timezone('Asia/Tashkent')).strftime('%Y-%m-%d, %H:%M')
        for admin in ADMINS:
            txt = f"Yangi foydalanuvchi qo'shildi:\n" \
                  f"<b>Vaqti:</b> {join}\n" \
                  f"<b>User:</b> <a href='tg://user?id={message.from_user.id}'>{message.from_user.first_name}</a>"
            await dp.bot.send_message(admin, txt, parse_mode='HTML')
            await asyncio.sleep(1)


@dp.callback_query_handler(text=['🇺🇿 O\'zbek', '🇷🇺 Русский'])
async def myorder(call: CallbackQuery):
    await dp.bot.delete_message(call.message.chat.id, call.message.message_id)
    # await dp.bot.delete_message(call.message.chat.id, call.message.message_id)
    if call.data == '🇺🇿 O\'zbek':
        users[call.from_user.id]['lang'] = 'uzb'
        await dp.bot.send_message(call.message.chat.id, f"Assalomu alekum {call.from_user.full_name}",
                                  reply_markup=menu)
    elif call.data == '🇷🇺 Русский':
        users[call.from_user.id]['lang'] = 'rus'
        await dp.bot.send_message(call.message.chat.id, f"Здравсттвуйте {call.from_user.full_name}",
                                  reply_markup=menu_rus)


@dp.message_handler(CommandStart(), state=OrderData)
async def show_menu2(message: Message, state: FSMContext):
    await state.finish()
    lang = users[message.from_user.id].get('lang', '-')
    if lang == 'rus':
        await message.answer(f"Здравсттвуйте {message.from_user.full_name}", reply_markup=menu_rus)
    else:
        await message.answer(f"Assalomu aleykum {message.from_user.full_name}", reply_markup=menu)


@dp.message_handler(CommandStart(), state=RegOrderData)
async def show_menu3(message: Message, state: FSMContext):
    await state.finish()
    lang = users[message.from_user.id].get('lang', '-')
    if lang == 'rus':
        await message.answer(f"Здравсттвуйте {message.from_user.full_name}", reply_markup=menu_rus)
    else:
        await message.answer(f"Assalomu alekum {message.from_user.full_name}", reply_markup=menu)


@dp.message_handler(text=['🍔 Buyurtma berish', '🍔 Заказать'])
async def show_menu4(message: Message):
    lang = users[message.from_user.id].get('lang', '-')

    def but_uzb():
        data = requests.get('http://213.136.69.4:8000/category/').json()

        but = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True, )
        but.add(*(KeyboardButton(text=str(num['title'])) for num in data))
        but.add(KeyboardButton(text='🛒 Korzina'), KeyboardButton(text='⬅️ Orqaga'))
        return but

    def but_rus():
        data = requests.get('http://213.136.69.4:8000/category/').json()

        but_rus = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True, )
        but_rus.add(*(KeyboardButton(text=str(num['title'])) for num in data))
        but_rus.add(KeyboardButton(text='🛒 Корзина'), KeyboardButton(text='⬅️ Назад'))
        return but_rus

    if lang == 'rus':
        await message.answer('Категории', reply_markup=but_rus())
    else:
        await message.answer('Kategoriyalar', reply_markup=but_uzb())
    await OrderData.category.set()


@dp.message_handler(text=['📦 Buyurtmalarim', '📦 Мои заказы'])
async def Order(message: Message):
    keyboard = types.InlineKeyboardMarkup()
    data = requests.get(f'http://213.136.69.4:8000/order/list/{message.from_user.id}/').json()
    lang = users[message.from_user.id].get('lang', '-')
    try:
        if data:
            if data['page_number'] != data['count'] and data['page_number'] == 1:
                keyboard.add(types.InlineKeyboardButton(f"{data['page_number']} / {data['count']}", callback_data='0'),
                             types.InlineKeyboardButton('➡️',
                                                        callback_data=ordcallback.new(num=data['page_number'] + 1)))
            elif data['page_number'] != data['count'] and data['page_number'] != 1:
                keyboard.add(
                    types.InlineKeyboardButton('⬅️', callback_data=ordcallback.new(num=data['page_number'] - 1)),
                    types.InlineKeyboardButton(f"{data['page_number']} / {data['count']}", callback_data='0'),
                    types.InlineKeyboardButton('➡️', callback_data=ordcallback.new(num=data['page_number'] + 1)))
            elif data['count'] == 1:
                keyboard.add(types.InlineKeyboardButton(f"{data['page_number']} / {data['count']}", callback_data='0'))
            elif data['page_number'] == data['count']:
                keyboard.add(
                    types.InlineKeyboardButton('⬅️', callback_data=ordcallback.new(num=data['page_number'] - 1)),
                    types.InlineKeyboardButton(f"{data['page_number']} / {data['count']}", callback_data='0'))

            if lang == 'rus':
                await message.answer(f'ID: #{data["results"][0]["id"]}A\n'
                                     f'Время: {data["results"][0]["created_at"]}\n'
                                     f'Телефон: {data["results"][0]["number"]}\n'
                                     f'Расходы: {data["results"][0]["price"]}\n'
                                     f'\nУсловие: {data["results"][0]["order"]}',
                                     reply_markup=keyboard)

            else:
                await message.answer(f'ID: #{data["results"][0]["id"]}A\n'
                                     f'Vaqti: {data["results"][0]["created_at"]}\n'
                                     f'Telefon: {data["results"][0]["number"]}\n'
                                     f'Narxi: {data["results"][0]["price"]}\n'
                                     f'\nHolati: {data["results"][0]["order"]}',
                                     reply_markup=keyboard)

    except:
        if lang == 'rus':
            await message.answer('У вас нет заказов')
        else:
            await message.answer('Sizda buyurtmalar yo\'q')


@dp.callback_query_handler(ordcallback.filter())
async def myorder(call: CallbackQuery, callback_data: dict):
    data = requests.get(f'http://213.136.69.4:8000/order/list/{call.from_user.id}/?page={callback_data.get("num")}').json()
    keyboard = types.InlineKeyboardMarkup()

    if data:
        try:
            if data['page_number'] == 1:
                keyboard.add(types.InlineKeyboardButton(f"{data['page_number']} / {data['count']}", callback_data='0'),
                             types.InlineKeyboardButton('➡️',
                                                        callback_data=ordcallback.new(num=data['page_number'] + 1)))
            elif data['page_number'] != data['count'] and data['page_number'] != 1:
                keyboard.add(
                    types.InlineKeyboardButton('⬅️', callback_data=ordcallback.new(num=data['page_number'] - 1)),
                    types.InlineKeyboardButton(f"{data['page_number']} / {data['count']}", callback_data='0'),
                    types.InlineKeyboardButton('➡️', callback_data=ordcallback.new(num=data['page_number'] + 1)))

            elif data['page_number'] == data['count']:
                keyboard.add(
                    types.InlineKeyboardButton('⬅️', callback_data=ordcallback.new(num=data['page_number'] - 1)),
                    types.InlineKeyboardButton(f"{data['page_number']} / {data['count']}", callback_data='0'))
            lang = users[call.from_user.id].get('lang', '-')
            if lang == 'rus':
                await dp.bot.edit_message_text(text=f'ID: #{data["results"][0]["id"]}A\n'
                                                    f'Время: {data["results"][0]["created_at"]}\n'
                                                    f'Телефон: {data["results"][0]["number"]}\n'
                                                    f'Расходы: {data["results"][0]["price"]}\n'
                                                    f'\nУсловие: {data["results"][0]["order"]}',
                                               chat_id=call.message.chat.id,
                                               message_id=call.message.message_id, reply_markup=keyboard)

            else:
                await dp.bot.edit_message_text(text=f'ID: #{data["results"][0]["id"]}A\n'
                                                    f'Vaqti: {data["results"][0]["created_at"]}\n'
                                                    f'Telefon: {data["results"][0]["number"]}\n'
                                                    f'Narxi: {data["results"][0]["price"]}\n'
                                                    f'\nHolati: {data["results"][0]["order"]}',
                                               chat_id=call.message.chat.id,
                                               message_id=call.message.message_id, reply_markup=keyboard)
        except:
            pass
    else:
        await call.answer('Sizda buyurtmalar yo\'q | У вас нет заказов')


@dp.message_handler(text=['⚙ Настройки', '⚙ Sozlamalar'])
async def settings(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    if lang == 'rus':
        await message.answer("Настройки", reply_markup=lang_ru)
        await LangState.back.set()
    else:
        await message.answer("Sozlamalar bo\'limi", reply_markup=lang_uz)
        await LangState.back.set()


@dp.message_handler(text=['🇺🇿 O\'zbek', '🇷🇺 Русский'], state=LangState.change)
async def settings(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    if lang == 'uzb':
        users[message.from_user.id]['lang'] = 'rus'
        await message.answer("Язык изменен", reply_markup=lang_ru)
        await LangState.back.set()
    else:
        users[message.from_user.id]['lang'] = 'uzb'
        await message.answer("Til o'zgardi", reply_markup=lang_uz)
        await LangState.back.set()


@dp.message_handler(text=['🇷🇺 Выберите язык', '🇺🇿 Tilni o\'zgartirish'], state=LangState.back)
async def settings(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    if lang == 'rus':
        await message.answer("Выберите язык", reply_markup=choise_lang)
        await LangState.change.set()
    else:
        await message.answer("Tilni tanlang", reply_markup=choise_lang)
        await LangState.change.set()


@dp.message_handler(text=['⬅️  Назад', '⬅️  Orqaga'], state=LangState.back)
async def settings(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    if lang == 'rus':
        await message.answer("🏠 Главное меню", reply_markup=menu_rus)
        await state.finish()
    else:
        await message.answer("🏠 Bosh Menu", reply_markup=menu)
        await state.finish()


@dp.message_handler(text=['⬅  Назад', '⬅  Bosh Menu'])
async def settings(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    if lang == 'rus':
        await state.finish()
        await message.answer("🏠 Главное меню", reply_markup=menu_rus)
    else:
        await message.answer("🏠 Bosh Menu", reply_markup=menu)
        await state.finish()


@dp.message_handler(text=['🛒 Korzina', '🛒 Корзина'], state=OrderData.category)
async def show_menu6(message: Message, state: FSMContext):
    but_uz = types.InlineKeyboardMarkup(row_width=1, )
    but_ru = types.InlineKeyboardMarkup(row_width=1, )
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
    x = 0
    txt = f''
    txt_rus = f''
    for i in data:
        txt += f'🔹<b>{i["product"]}</b>\n' \
               f'{i["count"]} x {i["price"]} = {int(i["price"]) * int(i["count"]):,} \n\n'
        x += i["price"] * int(i["count"])
        txt_rus += f'🔹<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {i["price"]} = {int(i["price"]) * int(i["count"]):,} \n\n'
    txt += f'<b>Umumiy:</b> {x:,} sum'.replace(',', ' ')
    txt_rus += f'<b>Общий:</b> {x:,} sum'.replace(',', ' ')

    but_uz.row(*(types.InlineKeyboardButton(f'✖️{i["product"]}',
                                            callback_data=my_callback.new(item=f'id_{i["id"]}')) for i in data))
    but_uz.add(types.InlineKeyboardButton('♻️Tozalash', callback_data=my_callback.new(item='clear')))
    but_uz.add(types.InlineKeyboardButton('✅ Rasmiylashtirish', callback_data=my_callback.new(item='order')))

    but_ru.row(*(types.InlineKeyboardButton(f'✖️{i["product"]}',
                                            callback_data=my_callback.new(item=f'id_{i["id"]}')) for i in data))
    but_ru.add(types.InlineKeyboardButton('♻️Уборка', callback_data=my_callback.new(item='clear')))
    but_ru.add(types.InlineKeyboardButton('✅ Регистрация', callback_data=my_callback.new(item='order')))

    if data:
        lang = users[message.from_user.id].get('lang', '-')
        if lang == 'rus':
            await message.answer('🛒Товары в корзине', reply_markup=menu_rus)
            await message.answer(txt_rus, reply_markup=but_ru, parse_mode='HTML')
            await state.finish()
        else:
            await message.answer('🛒Savatdagi mahsulotlar', reply_markup=menu)
            await message.answer(txt, reply_markup=but_uz, parse_mode='HTML')
            await state.finish()
    else:
        lang = users[message.from_user.id].get('lang', '-')
        if lang == 'rus':
            await message.answer('Корзина пуста, выберите товары и добавьте их в корзину', reply_markup=but_rus(),
                                 reply=True)
        else:
            await message.answer('Korzina bo\'sh, Mahsulotlarni tanlang va korzinaga qo\'shing', reply_markup=but_uzb(),
                                 reply=True)
        await OrderData.category.set()


@dp.message_handler(text=['🛒 Korzina', '🛒 Корзина'])
async def show_menu6(message: Message):
    but_uz = types.InlineKeyboardMarkup(row_width=1, )
    but_ru = types.InlineKeyboardMarkup(row_width=1, )
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
    x = 0
    txt = f'🛒Savatdagi mahsulotlar\n\n'
    txt_rus = f'🛒Товары в корзине\n\n'
    for i in data:
        txt += f'🔹<b>{i["product"]}</b>\n' \
               f'{i["count"]} x {i["price"]} = {int(i["price"]) * int(i["count"]):,} \n\n'
        x += i["price"] * int(i["count"])
        txt_rus += f'🔹<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {i["price"]} = {int(i["price"]) * int(i["count"]):,} \n\n'
    txt += f'<b>Umumiy:</b> {x:,} sum'.replace(',', ' ')
    txt_rus += f'<b>Общий:</b> {x:,} sum'.replace(',', ' ')

    but_uz.row(*(types.InlineKeyboardButton(f'✖️{i["product"]}',
                                            callback_data=my_callback.new(item=f'id_{i["id"]}')) for i in data))
    but_uz.add(types.InlineKeyboardButton('♻️Tozalash', callback_data=my_callback.new(item='clear')))
    but_uz.add(types.InlineKeyboardButton('✅ Rasmiylashtirish', callback_data=my_callback.new(item='order')))

    but_ru.row(*(types.InlineKeyboardButton(f'✖️{i["product"]}',
                                            callback_data=my_callback.new(item=f'id_{i["id"]}')) for i in data))
    but_ru.add(types.InlineKeyboardButton('♻️Уборка', callback_data=my_callback.new(item='clear')))
    but_ru.add(types.InlineKeyboardButton('✅ Регистрация', callback_data=my_callback.new(item='order')))

    if data:
        lang = users[message.from_user.id].get('lang', '-')

        if lang == 'rus':
            await message.answer(txt_rus, reply_markup=but_ru, parse_mode='HTML')
        else:
            await message.answer(txt, reply_markup=but_uz, parse_mode='HTML')

    else:
        lang = users[message.from_user.id].get('lang', '-')
        if lang == 'rus':
            await message.answer('Корзина пуста, выберите товары и добавьте их в корзину',
                                 reply_markup=but_uzb())
        else:
            await message.answer('Korzina bo\'sh, Mahsulotlarni tanlang va korzinaga qo\'shing', reply_markup=but_rus())
        await OrderData.category.set()


@dp.callback_query_handler(my_callback.filter(item='clear'))
async def korzinaclear(call: CallbackQuery, callback_data: dict):
    requests.get(url=f'http://213.136.69.4:8000/korzina/clear/{call.from_user.id}')

    lang = users[call.from_user.id].get('lang', '-')
    if lang == 'rus':
        await dp.bot.edit_message_text(text='🛒 Корзина очищена', chat_id=call.message.chat.id,
                                       message_id=call.message.message_id)
    else:
        await dp.bot.edit_message_text(text='🛒 Korzina tozalandi', chat_id=call.message.chat.id,
                                       message_id=call.message.message_id)


@dp.callback_query_handler(my_callback.filter(item='order'))
async def order(call: CallbackQuery, callback_data: dict):
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{call.from_user.id}').json()
    if data:
        await dp.bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        lang = users[call.from_user.id].get('lang', '-')
        if lang == 'rus':
            await dp.bot.send_message(chat_id=call.message.chat.id, text='Выберите тип оплаты', reply_markup=ordbut_rus)
        else:
            await dp.bot.send_message(chat_id=call.message.chat.id, text='To`lov turini tanlang', reply_markup=ordbut)
        await RegOrderData.pay.set()
    else:
        lang = users[call.from_user.id].get('lang', '-')
        if lang == 'rus':
            await call.answer(text="Корзина пуста", show_alert=True)
        else:
            await call.answer(text="Korzina bo'sh", show_alert=True)


@dp.callback_query_handler(my_callback.filter())
async def korzina(call: CallbackQuery, callback_data: dict):
    pk = callback_data.get('item').split('_')[1]
    requests.delete(url=f'http://213.136.69.4:8000/korzina/delete/{pk}')
    but_uz = types.InlineKeyboardMarkup(row_width=1, )
    but_ru = types.InlineKeyboardMarkup(row_width=1, )
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{call.from_user.id}').json()
    x = 0
    txt = f'🛒Savatdagi mahsulotlar\n\n'
    txt_rus = f'🛒Товары в корзине\n\n'
    for i in data:
        txt += f'🔹<b>{i["product"]}</b>\n' \
               f'{i["count"]} x {i["price"]} = {int(i["price"]) * int(i["count"]):,} \n\n'
        x += i["price"] * int(i["count"])
        txt_rus += f'🔹<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {i["price"]} = {int(i["price"]) * int(i["count"]):,} \n\n'
    txt += f'<b>Umumiy:</b> {x:,} sum'.replace(',', ' ')
    txt_rus += f'<b>Общий:</b> {x:,} sum'.replace(',', ' ')

    but_uz.row(*(types.InlineKeyboardButton(f'✖️{i["product"]}',
                                            callback_data=my_callback.new(item=f'id_{i["id"]}')) for i in data))
    but_uz.add(types.InlineKeyboardButton('♻️Tozalash', callback_data=my_callback.new(item='clear')))
    but_uz.add(types.InlineKeyboardButton('✅ Rasmiylashtirish', callback_data=my_callback.new(item='order')))

    but_ru.row(*(types.InlineKeyboardButton(f'✖️{i["product"]}',
                                            callback_data=my_callback.new(item=f'id_{i["id"]}')) for i in data))
    but_ru.add(types.InlineKeyboardButton('♻️Уборка', callback_data=my_callback.new(item='clear')))
    but_ru.add(types.InlineKeyboardButton('✅ Регистрация', callback_data=my_callback.new(item='order')))
    try:
        lang = users[call.from_user.id].get('lang', '-')
        if lang == 'rus':
            await dp.bot.edit_message_text(text=txt_rus, chat_id=call.message.chat.id,
                                           message_id=call.message.message_id, reply_markup=but_ru)
        else:
            await dp.bot.edit_message_text(text=txt, chat_id=call.message.chat.id,
                                           message_id=call.message.message_id, reply_markup=but_uz)

    except:
        lang = users[call.from_user.id].get('lang', '-')
        if lang == 'rus':
            await dp.bot.edit_message_text(text='Корзина пуста, выберите товары и добавьте их в корзину',
                                           chat_id=call.message.chat.id,
                                           message_id=call.message.message_id, reply_markup=but_ru)
        else:
            await dp.bot.edit_message_text(text='Korzina bo\'sh, Mahsulotlarni tanlang va korzinaga qo\'shing',
                                           chat_id=call.message.chat.id,
                                           message_id=call.message.message_id, reply_markup=but_uz)
        await OrderData.category.set()


@dp.message_handler(state=RegOrderData.pay)
async def regorder(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    if message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':
        if lang == 'rus':
            await message.answer('🏠 Главное меню', reply_markup=menu_rus)
        else:
            await message.answer('🏠 Bosh menu', reply_markup=menu)
        await state.finish()

    elif message.text == '💳 Click':
        await state.update_data(
            {"pay": message.text}
        )
        if lang == 'rus':
            await message.answer('Отправьте или введите свой номер телефона Пример: +998991234567',
                                 reply_markup=number_rus)
        else:
            await message.answer('Telefon raqamingizni yuboring yoki kiriting Misol: +998991234567',
                                 reply_markup=number)
        await RegOrderData.number.set()

    elif message.text == '💵 Naqd' or message.text == '💵 Наличные':
        await state.update_data(
            {"pay": message.text}
        )
        if lang == 'rus':
            await message.answer('Отправьте или введите свой номер телефона Пример: +998991234567',
                                 reply_markup=number_rus)
        else:
            await message.answer('Telefon raqamingizni yuboring yoki kiriting Misol: +998991234567',
                                 reply_markup=number)
        await RegOrderData.number.set()


@dp.pre_checkout_query_handler()
async def process_pre_checkout_query(message: types.Message, pre_checkout_query: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_query_id=pre_checkout_query.id,
                                        ok=True)
    await bot.send_message(chat_id=pre_checkout_query.from_user.id,
                           text="Xaridingiz uchun rahmat!")
    await bot.send_message(chat_id=ADMINS[0],
                           text=f"Quyidagi mahsulot sotildi: {pre_checkout_query.invoice_payload}\n"
                                f"ID: {pre_checkout_query.id}\n"
                                f"Telegram user: {pre_checkout_query.from_user.first_name}\n"
                                f"Xaridor: {pre_checkout_query.order_info.name}, tel: {pre_checkout_query.order_info.phone_number}")
    lang = users[message.from_user.id].get('lang', '-')
    if lang == 'rus':
        await message.answer('Отправьте или введите свой номер телефона Пример: +998991234567',
                             reply_markup=number_rus)
    else:
        await message.answer('Telefon raqamingizni yuboring yoki kiriting Misol: +998991234567',
                             reply_markup=number)

    await RegOrderData.number.set()


@dp.message_handler(state=RegOrderData.number)
@dp.message_handler(content_types='contact', state=RegOrderData.number)
async def regordernum(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')

    if message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':
        if lang == 'rus':
            await message.answer('Отправить тип платежа', reply_markup=ordbut_rus)
        else:
            await message.answer('To`lov turini yuboring', reply_markup=ordbut)
        await RegOrderData.pay.set()

    elif message.contact.phone_number:
        await state.update_data(
            {"number": message.contact.phone_number}
        )
        if lang == 'rus':
            await message.answer('Выберите тип доставки', reply_markup=delevery_rus)
        else:
            await message.answer('Yetkazib berish turini tanlang', reply_markup=delevery)
        await RegOrderData.delivery.set()
    elif len(message.text) == 12 or len(message.text) == 13:
        await state.update_data(
            {"number": message.text}
        )
        if lang == 'rus':
            await message.answer('Выберите тип доставки', reply_markup=delevery_rus)
        else:
            await message.answer('Yetkazib berish turini tanlang', reply_markup=delevery)
        await RegOrderData.delivery.set()
    else:
        await message.answer("Nomer xato! | Номер ошибки!", reply_markup=number)
        await RegOrderData.number.set()


@dp.message_handler(state=RegOrderData.delivery)
async def regorder2(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
    txt = ''
    txt_rus = ''
    x = 0
    for i in data:
        txt += f'<b>{i["product"]}</b>\n' \
               f'{i["count"]} x {i["price"]} = {int(i["price"]) * int(i["count"]):,}\n'
        txt_rus += f'<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {i["price"]} = {int(i["price"]) * int(i["count"]):,}\n'
        x += i["price"] * int(i["count"])
    txt += f'\n<b>Umumiy:</b> {x:,} sum'.replace(',', ' ')
    txt_rus += f'\n<b>Общий:</b> {x:,} sum'.replace(',', ' ')
    if message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':
        if lang == 'rus':
            await message.answer('Отправьте или введите свой номер телефона Пример: +998991234567',
                                 reply_markup=number_rus)
        else:
            await message.answer('Telefon raqamingizni yuboring yoki kiriting Misol: +998991234567',
                                 reply_markup=number)
        await RegOrderData.number.set()
    elif message.text == '🏫 Olib ketish' or message.text == '🏫 Самовывоз':
        await state.update_data(
            {"delevery": message.text}
        )
        data = await state.get_data()
        pay = data.get("pay")
        delever = data.get("delevery")
        text = f"<b>Sizning buyurtmangiz</b>\n<b>Nomer</b>:{data.get('number')}\n<b>To'lov</b>:{pay}\n<b>Yetkazib berish</b>:{delever}\n" \
               f"Kuryer buyurtmangizni sizga tezroq yetkazib berishi uchun" \
               f"<b>💬 Buyurtmaga kommentariy</b> - Qismiga uy va kvatira raqamini kiriting"
        text_rus = f"<b>Твоя очередь</b>\n<b>Номер</b>:{data.get('number')}\n<b>Оплата</b>:{pay}\n<b>Доставка</b>:{delever}\n" \
                   f"Чтобы курьер быстрее доставил вам заказ" \
                   f"<b> 💬 Комментарий к заказу </b> - Введите номер дома и квартиры в разделе"
        if lang == 'rus':
            await message.answer(f'{text_rus}\n\n{txt_rus},', reply_markup=checkbutton_rus)
        else:
            await message.answer(f'{text}\n\n{txt},', reply_markup=checkbutton)
        await RegOrderData.location.set()
    elif message.text == '🛵 Yetkazib berish' or message.text == '🛵 Доставка':
        await state.update_data(
            {"delevery": message.text}
        )
        if lang == 'rus':
            await message.answer(f'Введите адрес, отправьте текст или Локатцию', reply_markup=location_rus)
        else:
            await message.answer(f'Manzilni kiriting, tekst yoki lokatsiya yuboring', reply_markup=location)
        await RegOrderData.location.set()
    return lang


@dp.message_handler(content_types='location', state=RegOrderData.location)
@dp.message_handler(content_types='text', state=RegOrderData.location)
async def regorder2(message: Message, state: FSMContext):
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
    summa = 0
    product = ''
    b = ''
    full_price = 0
    for i in data:
        summa += i['price'] * i['count']
        a = str(summa)
        full_price += int(i["price"]) * int(i["count"])
        b = a.replace('.0', '00')
        product += f'{i["product"]}: ' \
                   f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}, '
    summa = int(float(b))
    await state.update_data(
        {"full_price": full_price}
    )
    await state.update_data(
        {"korzina": summa}
    )
    await state.update_data(
        {'product': product}
    )
    date = datetime.now(pytz.timezone('Asia/Tashkent')).strftime('%Y-%m-%d, %H:%M')
    lang = users[message.from_user.id].get('lang', '-')
    if message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':
        if lang == 'rus':
            await message.answer('Выберите тип доставки', reply_markup=delevery_rus)
        else:
            await message.answer('Yetkazib berish turini tanlang', reply_markup=delevery)

        await RegOrderData.delivery.set()

    elif message.text == '✅ Buyurtmani tasdiqlash' or message.text == '✅ Подтвердить заказ':
        # if lang == 'rus':
        #     await message.answer("Заказ принят! Мы скоро с Вами свяжемся", reply_markup=menu_rus)
        # else:
        #     await message.answer("Buyurtma qabul qilindi! Tez orada siz bilan bog'lanamiz", reply_markup=menu)
        txt = ''
        x = 0
        product = ''
        price = 0
        for i in data:
            txt += f'<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}\n'
            x += i["price"] * int(i["count"])
            product += f'{i["product"]}: ' \
                       f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}, '
            price += i["price"] * int(i["count"])
        txt += f'\n<b>Umumiy:</b> {x:,} sum'.replace(',', ' ')
        db = await state.get_data()
        pay = db.get("pay")
        num = db.get("number")
        delever = db.get("delevery")
        com = ''
        address = ''
        if db.get("pay") == '💳 Click':
            if lang == 'rus':
                data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
                summa = 0
                b = ''
                for i in data:
                    summa += i['price'] * i['count']
                    a = str(summa)
                    b = a.replace('.0', '00')
                summa = int(float(b))
                click = Product(
                    title="Оплата через Click",
                    description="🇷🇺 Доставка по Ташкенту\n\n" \
                                "Оплата за доставку принимается наличными\n" \
                                "Бесплатная доставка до 1 км\n" \
                                "От 1км до 3км - 5000сум\n" \
                                "3км и более - 5000 умов + 1300сумов закаждый километр\n" \
                                "/cancel чтобы отменить заказ",
                    currency="UZS",
                    prices=[
                        LabeledPrice(
                            label='Narxi',
                            amount=summa,
                        )
                    ],
                    start_parameter="create_invoice_python_book",
                )
                await bot.send_message(chat_id=message.from_user.id,
                                       text='Click Orqali To"lov',
                                       reply_markup=ReplyKeyboardRemove())

                await bot.send_invoice(chat_id=message.from_user.id,
                                       **click.generate_invoice(),
                                       payload="payload:praktikum")
            else:
                data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
                summa = 0
                b = ''
                for i in data:
                    summa += i['price'] * i['count']
                    a = str(summa)
                    b = a.replace('.0', '00')
                summa = int(float(b))
                click = Product(
                    title="Click orqali to'lov",
                    description="🇺🇿 Yetkazib berish Toshkent shahri bo'ylab\n\n" \
                                "Yetkazib berish to'lovi naqt pulda qabul qilinadi\n" \
                                "1 km gacha yetkazib berish bepul\n" \
                                "1 km dan 3 km gacha - 5000so'm\n" \
                                "3 km va undan ortiq - har bir kilometr uchun 5000 + 1300so'm\n " \
                                "/cancel bekor qilish uchun",
                    currency="UZS",
                    prices=[
                        LabeledPrice(
                            label='Narxi',
                            amount=summa,
                        )
                    ],
                    start_parameter="create_invoice_python_book",
                )
                await bot.send_message(chat_id=message.from_user.id,
                                       text='Click Orqali To"lov',
                                       reply_markup=ReplyKeyboardRemove())
                await bot.send_invoice(chat_id=message.from_user.id,
                                       **click.generate_invoice(),
                                       payload="payload:praktikum")
                await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
        if db.get('pay') == '💵 Naqd' or db.get('pay') == '💵 Наличные':
            if lang == 'rus':
                await message.answer("Заказ принят! Мы скоро с Вами свяжемся", reply_markup=menu_rus)
            if lang == 'uzb':
                await message.answer("Buyurtma qabul qilindi! Tez orada siz bilan bog'lanamiz", reply_markup=menu)
            if db.get("comment"):
                com += f'\n<b>Izoh</b>: {db.get("comment")}'
            res = Create_order(product, price, address, num, message.from_user.id)
            text = f"<b>Yangi buyurtma {date}</b>\n\nID: #{res[1]}A\n" \
                   f"<b>User: </b> <a href='tg://user?id={message.from_user.id}'>" \
                   f"{message.from_user.first_name}</a>\n" \
                   f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov:{pay}\nYetkazib berish:{delever}\n{com}\n{txt}"
            if db.get("address"):
                address = db.get("address")
                text = f"<b>Yangi buyurtma  {date}</b>\n\nID: #{res[1]}A\n<b>User: </b><a href='tg://user?id={message.from_user.id}'>" \
                       f"{message.from_user.first_name}</a>\n" \
                       f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov: {pay}\n" \
                       f"Yetkazib berish: {delever}\nManzil: {db.get('address')}\n{com}\n{txt}"

            for admin2 in ADMINS2:
                if db.get("latitude") and db.get("longitude"):
                    await dp.bot.send_location(admin2, latitude=db.get("latitude"), longitude=db.get("longitude"))
                await dp.bot.send_message(admin2, text, parse_mode='HTML')
            for admin in ADMINS:
                if db.get("latitude") and db.get("longitude"):
                    await dp.bot.send_location(admin, latitude=db.get("latitude"), longitude=db.get("longitude"))
                await dp.bot.send_message(admin, text, parse_mode='HTML',
                                          reply_markup=adminbut(chat_id=message.from_user.id,
                                                                lang=lang, id=res[1])
                                          )
            await state.finish()

    elif message.text == '❌ Bekor qilish' or message.text == '❌ Отмена' or message.text == '/cancel':
        if lang == 'rus':
            await message.answer("Заказ отменен", reply_markup=menu_rus)
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)

        else:
            await message.answer("Buyurtma bekor qilindi", reply_markup=menu)
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)

        await state.finish()
    elif message.text == '/start':
        if lang == 'rus':
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
            await message.answer("Заказ отменен", reply_markup=menu_rus)
        else:
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
            await message.answer("Buyurtma bekor qilindi", reply_markup=menu)
        await state.finish()

    elif message.text == '/developer':
        if lang == 'rus':
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
            await message.answer("Заказ отменен", reply_markup=menu_rus)
            await message.answer(f"Так же можно создать такого бота или любого бота"
                                 f"Свяжитесь с нами при необходимости: @Islombeknv")
        else:
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
            await message.answer("Buyurtma bekor qilindi", reply_markup=menu)
            await message.answer(f"Sizga ham shunday bot yoki har qanday bot yaratish "
                                 f"kerak bo'lsa biz bilan bog'laning: @Islombeknv")
        await state.finish()

    elif message.text == '💬 Buyurtmaga kommentariy' or message.text == '💬 Комментарий к заказу':
        if lang == 'rus':
            await message.answer("Введите комментарий", reply_markup=comback_rus)
        else:
            await message.answer("Izoh kiriting", reply_markup=comback)
        await RegOrderData.comment.set()

    elif message.location:
        address = get_address_from_coords(f"{message.location.longitude}, {message.location.latitude},")
        await state.update_data(
            {
                "address": address,
                "longitude": message.location.longitude,
                "latitude": message.location.latitude,
            }
        )
        txt = ''
        txt_rus = ''
        x = 0
        for i in data:
            txt += f'<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}\n'
            txt_rus += f'<b>{i["product"]}</b>\n' \
                       f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}\n'
            x += i["price"] * int(i["count"])
        txt += f'\n<b>Umumiy:</b> {x:,} sum'.replace(',', ' ')
        txt_rus += f'\n<b>Общий:</b> {x:,} sum'.replace(',', ' ')
        data = await state.get_data()
        pay = data.get("pay")
        num = data.get("number")
        delever = data.get("delevery")
        text = f"<b>Sizning buyurtmangiz</b>\n<b>Nomer</b>:{num}\n<b>To'lov</b>:{pay}\n<b>Yetkazib berish</b>:{delever}\n<b>Manzil</b>:{address}\n" \
               f"Kuryer buyurtmangizni sizga tezroq yetkazib berishi uchun" \
               f"<b>💬 Buyurtmaga kommentariy</b> - Qismiga uy va kvatira raqamini kiriting"
        text_rus = f"<b>Ваш заказ</b>\n<b>Номер</b>:{num}\n<b>оплата</b>:{pay}\n<b>Доставка</b>:{delever}\n<b>Расположение</b>:{address}\n" \
                   f"Чтобы курьер быстрее доставил вам заказ" \
                   f"<b> 💬 Комментарий к заказу </b> - Введите номер дома и квартиры в разделе"
        if lang == 'rus':
            await message.answer(f'{text_rus}\n\n{txt_rus},', reply_markup=checkbutton_rus)
        else:
            await message.answer(f'{text}\n\n{txt},', reply_markup=checkbutton)
        await RegOrderData.location.set()

    else:
        await state.update_data(
            {"address": message.text}
        )
        txt = ''
        txt_rus = ''
        x = 0
        for i in data:
            txt += f'<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}\n'
            txt_rus += f'<b>{i["product"]}</b>\n' \
                       f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}\n'
            x += i["price"] * int(i["count"])
        txt += f'\n<b>Umumiy:</b> {x:,} sum'.replace(',', ' ')
        txt_rus += f'\n<b>Общий:</b> {x:,} sum'.replace(',', ' ')
        data = await state.get_data()
        pay = data.get("pay")
        num = data.get("number")
        delever = data.get("delevery")
        address = data.get("address")
        text = f"<b>Sizning buyurtmangiz</b>\n<b>Nomer</b>:{num}\n<b>To'lov</b>:{pay}\n<b>Yetkazib berish</b>:{delever}\n<b>Manzil</b>:{address}\n" \
               f"Kuryer buyurtmangizni sizga tezroq yetkazib berishi uchun" \
               f"<b>💬 Buyurtmaga kommentariy</b> - Qismiga uy va kvatira raqamini kiriting"
        text_rus = f"<b>Ваш заказ</b>\n<b>Номер</b>:{num}\n<b>оплата</b>:{pay}\n<b>Доставка</b>:{delever}\n<b>Расположение</b>:{address}\n" \
                   f"Чтобы курьер быстрее доставил вам заказ" \
                   f"<b> 💬 Комментарий к заказу </b> - Введите номер дома и квартиры в разделе"
        if lang == 'rus':
            await message.answer(f'{text_rus}\n\n{txt_rus},', reply_markup=checkbutton_rus)
        else:
            await message.answer(f'{text}\n\n{txt},', reply_markup=checkbutton)
        await RegOrderData.location.set()


@dp.pre_checkout_query_handler(lambda query: True, state=RegOrderData.location)
async def checkout(pre_checkout_query: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(
        pre_checkout_query.id, ok=True,
        error_message="Aliens tried to steal your card's CVV," " but we successfully protected your credentials,"
                      " try to pay again in a few minutes, we need a small rest.")
    await RegOrderData.pay.set()


# @dp.message_handler(state='*')
@dp.message_handler(content_types=ContentTypes.SUCCESSFUL_PAYMENT, state=RegOrderData.pay)
async def got_payment(message: types.Message, state: FSMContext):
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
    date = datetime.now(pytz.timezone('Asia/Tashkent')).strftime('%Y-%m-%d, %H:%M')
    lang = users[message.from_user.id].get('lang', '-')
    await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
    await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 2)

    if lang == 'rus':
        await message.answer("Заказ принят! Мы скоро с Вами свяжемся", reply_markup=menu_rus)
    if lang == 'uzb':
        await message.answer("Buyurtma qabul qilindi! Tez orada siz bilan bog'lanamiz", reply_markup=menu)
    txt = ''
    db = await state.get_data()
    price = db.get('korzina')
    txt += f'\n<b>Umumiy:</b> {price} sum'.replace('00', ' ')
    product = str(db.get('product'))
    pay = db.get("pay")
    num = db.get("number")
    delever = db.get("delevery")
    com = ''
    address = ''
    if db.get("comment"):
        com += f'\n<b>Izoh</b>: {db.get("comment")}'
    res = Create_order(product, price, address, num, message.from_user.id)
    text = f"<b>Yangi buyurtma {date}</b>\n\nID: #{res[1]}A\n" \
           f"<b>User: </b> <a href='tg://user?id={message.from_user.id}'>" \
           f"{message.from_user.first_name}</a>\n" \
           f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov:{pay}\nYetkazib berish:{delever}\n{com}\nMahsulot:{product}\n\n{txt}"
    if db.get("address"):
        address = db.get("address")
        text = f"<b>Yangi buyurtma  {date}</b>\n\nID: #{res[1]}A\n<b>User: </b><a href='tg://user?id={message.from_user.id}'>" \
               f"{message.from_user.first_name}</a>\n" \
               f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov: {pay}\n" \
               f"Yetkazib berish: {delever}\nManzil: {db.get('address')}\n{com}\nMahsulot:{product}\n\n{txt}"

    for admin2 in ADMINS2:
        if db.get("latitude") and db.get("longitude"):
            await dp.bot.send_location(admin2, latitude=db.get("latitude"), longitude=db.get("longitude"))
        await dp.bot.send_message(admin2, text, parse_mode='HTML')
    for admin in ADMINS:
        if db.get("latitude") and db.get("longitude"):
            await dp.bot.send_location(admin, latitude=db.get("latitude"), longitude=db.get("longitude"))
        await dp.bot.send_message(admin, text, parse_mode='HTML',
                                  reply_markup=adminbut(chat_id=message.from_user.id,
                                                        lang=lang, id=res[1])
                                  )
    await state.finish()


@dp.message_handler(state=RegOrderData.comment)
async def regorder3(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
    txt = ''
    txt_rus = ''
    x = 0
    for i in data:
        txt += f'<b>{i["product"]}</b>\n' \
               f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}\n'
        txt_rus += f'<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}\n'
        x += i["price"] * int(i["count"])
    txt += f'\n<b>Umumiy:</b> {x:,} sum'.replace(',', ' ')
    txt_rus += f'\n<b>Общий:</b> {x:,} sum'.replace(',', ' ')
    data = await state.get_data()
    pay = data.get("pay")
    delever = data.get("delevery")
    text = f"<b>Sizning buyurtmangiz</b>\nNomer:{data.get('number')}\nTo'lov:{pay}\nYetkazib berish:{delever}\n" \
           f"Kuryer buyurtmangizni sizga tezroq yetkazib berishi uchun" \
           f"<b>💬 Buyurtmaga kommentariy</b> - Qismiga uy va kvatira raqamini kiriting"
    text_rus = f"<b>Ваш заказ</b>\nНомер:{data.get('number')}\nоплата:{pay}\nДоставка:{delever}\n" \
               f"Чтобы курьер быстрее доставил вам заказ" \
               f"<b> 💬 Комментарий к заказу </b> - Введите номер дома и квартиры в разделе"

    if data.get("address"):
        text = f"<b>Sizning buyurtmangiz</b>" \
               f"\nNomer:{data.get('number')}\nTo'lov:{pay}\n" \
               f"Yetkazib berish:{delever}\nManzil:{data.get('address')}\n" \
               f"Kuryer buyurtmangizni sizga tezroq yetkazib berishi uchun" \
               f"<b>💬 Buyurtmaga kommentariy</b> - Qismiga uy va kvatira raqamini kiriting"
        text_rus = f"<b>Ваш заказ</b>\nНомер:{data.get('number')}\nоплата:{pay}\nДоставка:{delever}Адрес:{data.get('address')}\n"

    if message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':
        if lang == 'rus':
            await message.answer(f'{text_rus}\n{txt_rus},', reply_markup=checkbutton_rus)
        else:
            await message.answer(f'{text}\n{txt},', reply_markup=checkbutton)
        await RegOrderData.location.set()
    else:
        await state.update_data(
            {"comment": message.text}
        )
        if lang == 'rus':
            await message.answer(f'{text_rus}\n<b>Примечание</b>: {message.text}\n\n{txt_rus}',
                                 reply_markup=checkbutton_rus)
        else:
            await message.answer(f'{text}\n<b>Izoh</b>: {message.text}\n\n{txt}', reply_markup=checkbutton)
        await RegOrderData.confirm.set()


@dp.message_handler(content_types='text', state=RegOrderData.confirm)
async def regorder4(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    date = datetime.now(pytz.timezone('Asia/Tashkent')).strftime('%Y-%m-%d, %H:%M')
    if message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':
        if lang == 'rus':
            await message.answer('Выберите тип доставки', reply_markup=delevery_rus)
        else:
            await message.answer('Yetkazib berish turini tanlang', reply_markup=delevery)
        await RegOrderData.delivery.set()

    elif message.text == '✅ Buyurtmani tasdiqlash' or message.text == '✅ Подтвердить заказ':
        data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
        txt = ''
        x = 0
        product = ''
        price = 0
        for i in data:
            txt += f'<b>{i["product"]}</b>\n' \
                   f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}\n'
            x += i["price"] * int(i["count"])
            product += f'{i["product"]}: ' \
                       f'{i["count"]} x {int(i["price"])} = {int(i["price"]) * int(i["count"]):,}, '
            price += i["price"] * int(i["count"])
        db = await state.get_data()
        summm = db.get('korzina')
        product = db.get('product')
        price += summm
        txt += f'\n<b>Umumiy:</b> {summm:,} sum'
        pay = db.get("pay")
        num = db.get("number")
        delever = db.get("delevery")
        com = ''
        address = ''
        res = Create_order(product, price, address, num, message.from_user.id)
        if db.get("comment"):
            com += f'<b>Izoh</b>: {db.get("comment")}'
        text = f"<b>Yangi buyurtma {date}</b>\n\nID: #{res[1]}A\n<b>User: </b> <a href='tg://user?id={message.from_user.id}'>" \
               f"{message.from_user.first_name}</a>\n" \
               f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov:{pay}\nYetkazib berish:{delever}\n{com}\n{txt}"
        if db.get("pay") == '💳 Click':
            if lang == 'rus':
                # b = ''
                # for i in data:
                #     summa += int(i['price']) * int(i['count'])
                #     a = str(summa)
                #     b += a.replace('.0', '00')
                # summa = int(b)
                click = Product(
                    title="Оплата через Click",
                    description="🇷🇺 Доставка по Ташкенту\n\n" \
                                "Оплата за доставку принимается наличными\n" \
                                "Бесплатная доставка до 1 км\n" \
                                "От 1км до 3км - 5000сум\n" \
                                "3км и более - 5000 умов + 1300сумов закаждый километр\n" \
                                "/cancel чтобы отменить заказ",
                    currency="UZS",
                    prices=[
                        LabeledPrice(
                            label='Narxi',
                            amount=summm,
                        )
                    ],
                    start_parameter="create_invoice_python_book",
                )
                await bot.send_message(chat_id=message.from_user.id,
                                       text='Click Orqali To"lov',
                                       reply_markup=ReplyKeyboardRemove())

                await bot.send_invoice(chat_id=message.from_user.id,
                                       **click.generate_invoice(),
                                       payload="payload:praktikum")
            else:
                click = Product(
                    title="Click orqali to'lov",
                    description="🇺🇿 Yetkazib berish Toshkent shahri bo'ylab\n\n" \
                                "Yetkazib berish to'lovi naqt pulda qabul qilinadi\n" \
                                "1 km gacha yetkazib berish bepul\n" \
                                "1 km dan 3 km gacha - 5000so'm\n" \
                                "3 km va undan ortiq - har bir kilometr uchun 5000 + 1300so'm\n " \
                                "/cancel bekor qilish uchun",
                    currency="UZS",
                    prices=[
                        LabeledPrice(
                            label='Narxi',
                            amount=summm,
                        )
                    ],
                    start_parameter="create_invoice_python_book",
                )
                await bot.send_message(chat_id=message.from_user.id,
                                       text='Click Orqali To"lov',
                                       reply_markup=ReplyKeyboardRemove())
                await bot.send_invoice(chat_id=message.from_user.id,
                                       **click.generate_invoice(),
                                       payload="payload:praktikum")
                await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)

        if db.get('pay') == '💵 Naqd' or db.get('pay') == '💵 Наличные':
            if lang == 'rus':
                await message.answer("Заказ принят! Мы скоро с Вами свяжемся", reply_markup=menu_rus)
            if lang == 'uzb':
                await message.answer("Buyurtma qabul qilindi! Tez orada siz bilan bog'lanamiz", reply_markup=menu)
            if db.get("comment"):
                com += f'\n<b>Izoh</b>: {db.get("comment")}'
            res = Create_order(product, price, address, num, message.from_user.id)
            text = f"<b>Yangi buyurtma {date}</b>\n\nID: #{res[1]}A\n" \
                   f"<b>User: </b> <a href='tg://user?id={message.from_user.id}'>" \
                   f"{message.from_user.first_name}</a>\n" \
                   f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov:{pay}\nYetkazib berish:{delever}\n{com}\n{txt}"
            if db.get("address"):
                address = db.get("address")
                text = f"<b>Yangi buyurtma  {date}</b>\n\nID: #{res[1]}A\n<b>User: </b><a href='tg://user?id={message.from_user.id}'>" \
                       f"{message.from_user.first_name}</a>\n" \
                       f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov: {pay}\n" \
                       f"Yetkazib berish: {delever}\nManzil: {db.get('address')}\n{com}\n{txt}"

            for admin2 in ADMINS2:
                if db.get("latitude") and db.get("longitude"):
                    await dp.bot.send_location(admin2, latitude=db.get("latitude"), longitude=db.get("longitude"))
                await dp.bot.send_message(admin2, text, parse_mode='HTML')
            for admin in ADMINS:
                if db.get("latitude") and db.get("longitude"):
                    await dp.bot.send_location(admin, latitude=db.get("latitude"), longitude=db.get("longitude"))
                await dp.bot.send_message(admin, text, parse_mode='HTML',
                                          reply_markup=adminbut(chat_id=message.from_user.id,
                                                                lang=lang, id=res[1])
                                          )
            await state.finish()

    elif message.text == '❌ Bekor qilish' or message.text == '❌ Отмена' or message.text == '/cancel':
        if lang == 'rus':
            await message.answer("Заказ отменен", reply_markup=menu_rus)
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
        else:
            await message.answer("Buyurtma bekor qilindi", reply_markup=menu)
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)

        await state.finish()
    elif message.text == '/start':
        if lang == 'rus':
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
            await message.answer("Заказ отменен", reply_markup=menu_rus)
        else:
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
            await message.answer("Buyurtma bekor qilindi", reply_markup=menu)
        await state.finish()

    elif message.text == '/developer':
        if lang == 'rus':
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
            await message.answer("Заказ отменен", reply_markup=menu_rus)
            await message.answer(f"Так же можно создать такого бота или любого бота"
                                 f"Свяжитесь с нами при необходимости: @Islombeknv")
        else:
            await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
            await message.answer("Buyurtma bekor qilindi", reply_markup=menu)
            await message.answer(f"Sizga ham shunday bot yoki har qanday bot yaratish "
                                 f"kerak bo'lsa biz bilan bog'laning: @Islombeknv")
        await state.finish()

    elif message.text == '💬 Buyurtmaga kommentariy' or message.text == '💬 Комментарий к заказу':
        if lang == 'rus':
            await message.answer("Введите комментарий", reply_markup=comback_rus)
        else:
            await message.answer("Izoh kiriting", reply_markup=comback)
        await RegOrderData.comment.set()
    return message.from_user.id


@dp.pre_checkout_query_handler(lambda query: True, state=RegOrderData.confirm)
async def checkoutt(pre_checkout_query: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(
        pre_checkout_query.id, ok=True,
        error_message="Aliens tried to steal your card's CVV," " but we successfully protected your credentials,"
                      " try to pay again in a few minutes, we need a small rest.")
    await RegOrderData.pay.set()


# @dp.message_handler(state='*')
@dp.message_handler(content_types=ContentTypes.SUCCESSFUL_PAYMENT, state=RegOrderData.pay)
async def got_payment(message: types.Message, state: FSMContext):
    data = requests.get(f'http://213.136.69.4:8000/korzina/list/{message.from_user.id}').json()
    date = datetime.now(pytz.timezone('Asia/Tashkent')).strftime('%Y-%m-%d, %H:%M')
    lang = users[message.from_user.id].get('lang', '-')
    await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 1)
    await bot.delete_message(chat_id=message.from_user.id, message_id=message.message_id - 2)

    if lang == 'rus':
        await message.answer("Заказ принят! Мы скоро с Вами свяжемся", reply_markup=menu_rus)
    if lang == 'uzb':
        await message.answer("Buyurtma qabul qilindi! Tez orada siz bilan bog'lanamiz", reply_markup=menu)
    txt = ''
    db = await state.get_data()
    price = db.get('full_orice')
    txt += f'\n<b>Umumiy:</b> {price:,} sum'.replace(',', ' ')
    product = str(db.get('product'))
    pay = db.get("pay")
    num = db.get("number")
    delever = db.get("delevery")
    com = ''
    address = ''
    if db.get("comment"):
        com += f'\n<b>Izoh</b>: {db.get("comment")}'
    res = Create_order(product, price, address, num, message.from_user.id)
    text = f"<b>Yangi buyurtma {date}</b>\n\nID: #{res[1]}A\n" \
           f"<b>User: </b> <a href='tg://user?id={message.from_user.id}'>" \
           f"{message.from_user.first_name}</a>\n" \
           f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov:{pay}\nYetkazib berish:{delever}\n{com}\n{product}\n{txt}"
    if db.get("address"):
        address = db.get("address")
        text = f"<b>Yangi buyurtma  {date}</b>\n\nID: #{res[1]}A\n<b>User: </b><a href='tg://user?id={message.from_user.id}'>" \
               f"{message.from_user.first_name}</a>\n" \
               f"Nomer: <a href='tel:+{num}'> +{num} </a>\nTo'lov: {pay}\n" \
               f"Yetkazib berish: {delever}\nManzil: {db.get('address')}\n{com}\n{product}\n{txt}"

    for admin2 in ADMINS2:
        if db.get("latitude") and db.get("longitude"):
            await dp.bot.send_location(admin2, latitude=db.get("latitude"), longitude=db.get("longitude"))
        await dp.bot.send_message(admin2, text, parse_mode='HTML')
    for admin in ADMINS:
        if db.get("latitude") and db.get("longitude"):
            await dp.bot.send_location(admin, latitude=db.get("latitude"), longitude=db.get("longitude"))
        await dp.bot.send_message(admin, text, parse_mode='HTML',
                                  reply_markup=adminbut(chat_id=message.from_user.id,
                                                        lang=lang, id=res[1])
                                  )
    await state.finish()


@dp.message_handler(text=['⬅ Bosh Menu', '⬅️  Главное меню'], state='*')
async def show_menu5(message: Message):
    lang = users[message.from_user.id].get('lang')
    if lang == 'uzb':
        await message.answer(f"Bosh Menu", reply_markup=menu)
    else:
        await message.answer(f"Главное меню", reply_markup=menu_rus)


@dp.message_handler(Command('cancel'), state='*')
async def cancel_pay(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang')
    if lang == 'uzb':
        await message.answer(f"Bosh Menu", reply_markup=menu)
        await state.finish()
    else:
        await message.answer(f"Главное меню", reply_markup=menu_rus)
        await state.finish()


@dp.message_handler(Command('rek'))
async def rek(message: Message):
    await message.answer("Matnni Kiriting", reply_markup=bosh_uz)
    await RekData.text.set()


@dp.message_handler(state=RekData.text)
async def rek_text(message: types.Message, state: FSMContext):
    if message.text == '⬅  Bosh Menu':
        await message.answer('Bosh menu', reply_markup=menu)
        await state.finish()
    else:
        rek_text = message.text
        await state.update_data(
            {"text": rek_text}
        )

        await message.answer("Rasmni kiriting", reply_markup=bosh_uz)
        await RekData.next()


import asyncio
import logging

from aiogram import Bot, Dispatcher, types
from aiogram.utils import exceptions, executor

logging.basicConfig(level=logging.INFO)
log = logging.getLogger('broadcast')


@dp.message_handler(state=RekData.image, content_types=types.ContentTypes.PHOTO)
async def rek_text(message: types.Message, state: FSMContext):
    if message.text == '⬅️  Bosh Menu':
        await state.finish()
        await message.answer('Bosh menu', reply_markup=menu)
    else:
        user_id = message.from_user.id

        image = message.photo[-1].file_id
        data = await state.get_data()
        text = data.get("text")
        userss = requests.get('http://213.136.69.4:8000/user/').json()
        for user in userss:
            try:
                await bot.send_photo(chat_id=int(user['tg_id']), photo=image, caption=text)
            except exceptions.BotBlocked:
                continue
            await asyncio.sleep(0.20)
        await state.finish()
        await message.answer("Jo'natildi", reply_markup=menu)


@dp.message_handler(Command('jsonFile'))
async def jsonnn(message: Message):
    userss = requests.get('http://213.136.69.4:8000/user/').json()
    user_list = []
    for user in userss:
        user_dict = {}
        user_dict['id'] = user['id']
        user_dict['tg_id'] = user['tg_id']
        user_dict['username'] = user['username']
        user_dict['first_name'] = user['first_name']
        user_dict['last_name'] = user['first_name']
        user_list.append(user_dict)
        await asyncio.sleep(0.5)
    with open("users.json", "w") as outfile:
        json.dump(user_list, outfile)
    document = open('users.json')
    await bot.send_document(message.from_user.id, document=document)
    # try:
    #     await bot.sef(chat_id=int(user['tg_id']), )
    # except exceptions.BotBlocked:
    #     continue
    # await asyncio.sleep(0.5)
    # await state.finish()
    # await message.answer("Bajarildi", reply_markup=menu)


@dp.message_handler(text=['ℹ️ О нас', 'ℹ️ Biz haqimizda'])
async def show_menu5(message: Message):
    lang = users[message.from_user.id].get('lang')
    photo = InputFile("papayes.jpg")
    text_uz = f"☎ Aloqa markazi 👇\n" \
              f"1)+998935717673\n" \
              f"2)+998977087528\n" \
              f"3)+998712947528\n" \
              f"<b>🧑🏻‍💻Admin: </b> <a href='tg://user?id=1858302506'>" \
              f"M U R A N O</a>\n" \
              f"🕒 Ish vaqti:08:00 – 03:00\nBesharik ko'chasi, Тошкент\n🛵 Yetgazib berish\n" \
              f"Manzilimiz 👇"
    text_ru = f"☎ Единый call центр 👇\n" \
              f"1)+998935717673\n" \
              f"2)+998977087528\n" \
              f"3)+998712947528\n" \
              f"<b>🧑🏻‍💻Admin: </b> <a href='tg://user?id=1858302506'>" \
              f"M U R A N O</a>\n" \
              f"🕒 Режим работы:08:00 – 03:00\nBesharik ko'chasi, Тошкент\n🛵 доставка\n" \
              f"Наше место нахождения 👇"

    if lang == 'uzb':
        await message.answer_photo(photo=photo, parse_mode=ParseMode.HTML, caption=text_uz)
        await message.answer_location(41.287439371614106, 69.34712096931653)
    else:
        await message.answer_photo(photo=photo, parse_mode='HTML', caption=text_ru)
        await message.answer_location(41.287439371614106, 69.34712096931653)
