from aiogram.dispatcher.filters.state import StatesGroup, State


class OrderData(StatesGroup):
    category = State()
    products = State()
    detail = State()
    order = State()
    click = State()


class RegOrderData(StatesGroup):
    number = State()
    delivery = State()
    location = State()
    comment = State()
    confirm = State()
    pay = State()


class LangState(StatesGroup):
    back = State()
    change = State()