from aiogram.fsm.state import StatesGroup, State


class AddOlympiad(StatesGroup):
    name = State()
    date = State()
    price = State()
    location = State()
    limit = State()
    subjects = State()
    categories = State()


class EditOlympiad(StatesGroup):
    value = State()


class Broadcast(StatesGroup):
    message_text = State()
