from aiogram import types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.builtin import CommandHelp
from aiogram.types import Message

from keyboards.default.newkeyboards import menu, menu_rus
from loader import dp
from states.orderState import RegOrderData, OrderData
from handlers.users.start import users

@dp.message_handler(commands='developer')
async def show_menu(message: Message):
    lang = users[message.from_user.id].get('lang')
    if lang == 'uzb':
        await message.answer(f"Sizga ham shunday bot yoki har qanday bot yaratish "
                             f"kerak bo'lsa biz bilan bog'laning: @Islombeknv", reply_markup=menu)
    else:
        await message.answer(f"Так же можно создать такого бота или любого бота"
                             f"Свяжитесь с нами при необходимости: @Islombeknv", reply_markup=menu_rus)


@dp.message_handler(commands='developer', state=OrderData)
async def show_menu(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang')

    if lang == 'uzb':
        await message.answer(f"Sizga ham shunday bot yoki har qanday bot yaratish "
                             f"kerak bo'lsa biz bilan bog'laning: @Islombeknv", reply_markup=menu)
    else:
        await message.answer(f"Так же можно создать такого бота или любого бота"
                             f"Свяжитесь с нами при необходимости: @Islombeknv", reply_markup=menu_rus)
    await state.finish()


@dp.message_handler(commands='developer', state=RegOrderData)
async def show_menu(message: Message, state: FSMContext):
    lang = users[message.from_user.id].get('lang')
    if lang == 'uzb':
        await message.answer(f"Sizga ham shunday bot yoki har qanday bot yaratish "
                             f"kerak bo'lsa biz bilan bog'laning: @Islombeknv", reply_markup=menu)
    else:
        await message.answer(f"Так же можно создать такого бота или любого бота"
                             f"Свяжитесь с нами при необходимости: @Islombeknv", reply_markup=menu_rus)
    await state.finish()