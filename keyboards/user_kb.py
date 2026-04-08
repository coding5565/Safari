from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
)


def olympiad_select_kb(olympiads):
    buttons = [
        [InlineKeyboardButton(
            text=f"🏆 {o['name']}  |  📅 {o['date']}  |  💰 {int(o['price']):,} so'm",
            callback_data=f"reg_oly_{o['id']}"
        )] for o in olympiads
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def subject_kb(subjects, selected):
    buttons = [
        [InlineKeyboardButton(
            text=f"{'✅ ' if s in selected else ''}{s}",
            callback_data=f"usubj_{s}"
        )] for s in subjects
    ]
    if selected:
        buttons.append([InlineKeyboardButton(text="✔️ Davom etish", callback_data="usubj_done")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def category_kb(categories):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=c, callback_data=f"ucat_{c}")] for c in categories
    ])


def phone_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📞 Raqamni ulashish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )


def remove_kb():
    return ReplyKeyboardRemove()


def confirm_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="confirm_reg")],
        [InlineKeyboardButton(text="🔄 Boshidan boshlash", callback_data="restart_reg")],
    ])


def back_to_main_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="main_menu")]
    ])


def subscribe_kb(channels):
    buttons = []
    for i, channel in enumerate(channels, 1):
        url = f"https://t.me/{channel.replace('@', '')}"
        buttons.append([InlineKeyboardButton(text=f"📢 {i}-kanalga a'zo bo'lish", url=url)])

    buttons.append([InlineKeyboardButton(text="✅ Tekshirish", callback_data="check_subscription")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
