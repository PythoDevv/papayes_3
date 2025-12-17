import requests
from aiogram import types
from aiogram.dispatcher import FSMContext
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from keyboards.default.mahsulotSoni import mah_miqdori_uz, mah_miqdori_rus
from keyboards.default.newkeyboards import menu, menu_rus
from keyboards.default.orderkeyboards import but_uzb, but_rus
from states.orderState import OrderData
from loader import dp, bot
from save import save_korzina
from handlers.users.start import users
import urllib.parse

@dp.message_handler(state=OrderData.category)
async def products(message: types.Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    if message.text == '🏠 Bosh menyu' or message.text == '🏠 Главное меню':
        if lang == 'rus':
            await message.answer('🏠 Главное меню', reply_markup=menu_rus)
        else:
            await message.answer('🏠 Bosh menu', reply_markup=menu)
        await state.finish()

    elif message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':
        if lang == 'rus':
            await message.answer('🏠 Главное меню', reply_markup=menu_rus)
        else:
            await message.answer('🏠 Bosh menu', reply_markup=menu)
        await state.finish()
    try:
        data = requests.get(f'http://213.136.69.4:8000/category/{message.text}').json()
        # if data:
        #     for x in data:
        #         keyboard_2 = []
        #         keyboard_2.append(
        #             KeyboardButton(
        #                 text=f"{x['title']}"
        #             )
        #         )
        #         prod_key = ReplyKeyboardMarkup(
        #             keyboard=[
        #                 keyboard_2,
        #                 [
        #                     KeyboardButton(text='🏠 Bosh menyu'),
        #                     KeyboardButton(text='⬅ Orqaga')
        #                 ],
        #             ],
        #             resize_keyboard=True,
        #             row_width=2
        #         )
        #         prod_key_rus = ReplyKeyboardMarkup(
        #             keyboard=[
        #                 keyboard_2,
        #                 [
        #                     KeyboardButton(text='🏠 Главное меню'),
        #                     KeyboardButton(text='⬅️ Назад')
        #                 ],
        #             ],
        #             resize_keyboard=True,
        #             row_width=2
        #         )
        #         await bot.send_chat_action(message.chat.id, 'typing')

        if requests.get(f'http://213.136.69.4:8000/category/{message.text}').json():
            text = message.text
            await state.update_data(
                {"text": text}
            )

            prod_key = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True, )
            prod_key.add(*(KeyboardButton(text=str(num['title'])) for num in
                           requests.get(f'http://213.136.69.4:8000/category/{message.text}').json()))
            prod_key.add(KeyboardButton(text='🏠 Bosh menyu'), KeyboardButton(text='⬅️ Orqaga'))

            prod_key_rus = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True, )
            prod_key_rus.add(*(KeyboardButton(text=str(num['title'])) for num in
                               requests.get(f'http://213.136.69.4:8000/category/{message.text}').json()))
            prod_key_rus.add(KeyboardButton(text='🏠 Главное меню'), KeyboardButton(text='⬅️ Назад'))

            if lang == 'rus':
                await message.answer('Продукты', reply_markup=prod_key_rus)
            else:
                await message.answer('Mahsulotlar', reply_markup=prod_key)
            await OrderData.products.set()
    except:
        pass


@dp.message_handler(state=OrderData.products)
async def products_detail(message: types.Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    query = urllib.parse.quote(message.text)  # This will encode spaces and symbols properly
    
    url = f'http://213.136.69.4:8000/product/?q={query}'
    detail_prod = requests.get(url).json()

    if message.text == '🏠 Bosh menyu' or message.text == '🏠 Главное меню':
        if lang == 'rus':
            await message.answer('🏠 Главное меню', reply_markup=menu_rus)
        else:
            await message.answer('🏠 Bosh menu', reply_markup=menu)
        await state.finish()

    elif message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':

        if lang == 'rus':
            await message.answer('Категории', reply_markup=but_rus())
        else:
            await message.answer('Ichki kategoriyalar', reply_markup=but_uzb())
        await OrderData.category.set()
    #print(detail_prod)
    for y in detail_prod:
        
       # continue
        text = f"{y['title']}\n{y['description']}\n{y['price']:,} sum"
        await message.answer_photo(photo=requests.get(y['image']).content, caption=text)
        if lang == 'rus':
            await message.answer('Выберите или введите сумму', reply_markup=mah_miqdori_rus)
        else:
            await message.answer('Miqdorini tanlang yoki kiriting', reply_markup=mah_miqdori_uz)
        await OrderData.detail.set()
        await state.update_data(
            {
                "title": y['title'],
                "price": y['price']
            }
        )


@dp.message_handler(state=OrderData.detail)
async def products_detail(message: types.Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang', '-')
    try:
        if message.text == '🏠 Bosh menyu' or message.text == '🏠 Главное меню':
            if lang == 'rus':   
                await message.answer('🏠 Главное меню', reply_markup=menu_rus)
            else:
                await message.answer('🏠 Bosh menu', reply_markup=menu)
            await state.finish()

        elif message.text == '⬅️ Orqaga' or message.text == '⬅️ Назад':
            data = await state.get_data()
            text = data.get('text')
            prod_key = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True, )
            prod_key.add(*(KeyboardButton(text=str(num['title'])) for num in
                           requests.get(f'http://213.136.69.4:8000/category/{text}').json()))
            prod_key.add(KeyboardButton(text='🏠 Bosh menyu'), KeyboardButton(text='⬅️ Orqaga'))

            prod_key_rus = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True, )
            prod_key_rus.add(*(KeyboardButton(text=str(num['title'])) for num in
                               requests.get(f'http://213.136.69.4:8000/category/{text}').json()))
            prod_key_rus.add(KeyboardButton(text='🏠 Главное меню'), KeyboardButton(text='⬅️ Назад'))
            if lang == 'rus':
                await message.answer('Продукты', reply_markup=prod_key_rus)
            else:
                await message.answer('Mahsulotlar', reply_markup=prod_key)
            await OrderData.products.set()

        elif int(message.text):
            data = await state.get_data()
            save_korzina(message, data.get("title"), data.get("price"), message.text)
            if lang == 'rus':
                await message.answer('Товар добавлен в корзину, что нибудь еще?', reply_markup=but_rus())
            else:
                await message.answer('Mahsulot savatchaga qoshildi, davom etamizmi?', reply_markup=but_uzb())
            await OrderData.category.set()
    except:
        if lang == 'rus':
            await message.answer('ошибка')
        else:
            await message.answer('Siz noto\'g\'ri malimot kiritdingiz. Miqdorini tanlang yoki kiriting!')
