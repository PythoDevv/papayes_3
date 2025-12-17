from aiogram.dispatcher.filters.state import StatesGroup, State


class RekData(StatesGroup):
    text = State()
    image = State()
    send=State()