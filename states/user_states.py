from aiogram.fsm.state import StatesGroup, State


class Registration(StatesGroup):
    subject = State()
    category = State()
    full_name = State()
    phone = State()
    school = State()
    confirm = State()
