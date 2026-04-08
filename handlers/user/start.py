from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from keyboards.user_kb import olympiad_select_kb
import db

router = Router()


async def _start_text(rows):
    text = "🏆 <b>Olimpiada Management System</b>\n\n👋 Assalomu alaykum!\nQuyidagi olimpiadalardan birini tanlang:\n\n"
    for o in rows:
        s = await db.get_statistics(o['id'])
        text += (
            f"🏆 <b>{o['name']}</b>\n"
            f"📅 {o['date']}  |  📍 {o['location']}\n"
            f"💰 {int(o['price']):,} so'm  |  👥 {s['accepted']}/{o['limit_count'] or '∞'}\n\n"
        )
    return text


@router.message(Command("start"))
async def user_start(message: Message):
    rows = await db.get_all_olympiads()
    if not rows:
        return await message.answer(
            "👋 Assalomu alaykum!\n\n😔 Hozircha faol olimpiadalar mavjud emas.\nKuting, tez orada e'lon qilinadi!"
        )
    text = await _start_text(rows)
    await message.answer(text, reply_markup=olympiad_select_kb(rows), parse_mode="HTML")


@router.callback_query(F.data == "main_menu")
async def main_menu(callback: CallbackQuery):
    rows = await db.get_all_olympiads()
    if not rows:
        return await callback.message.edit_text("😔 Hozircha faol olimpiadalar mavjud emas.")
    text = await _start_text(rows)
    await callback.message.edit_text(text, reply_markup=olympiad_select_kb(rows), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "check_subscription")
async def check_sub_handler(callback: CallbackQuery):
    # This will only be called if the user is subscribed (because of Middleware)
    await callback.message.answer("✅ Tabriklaymiz! Siz barcha kanallarga muvaffaqiyatli a'zo bo'ldingiz.")
    await main_menu(callback)
