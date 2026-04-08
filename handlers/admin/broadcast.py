from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from states.admin_states import Broadcast
from keyboards.admin_kb import admin_main_kb
from config import ADMIN_IDS
import db

router = Router()


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


@router.callback_query(F.data == "admin_broadcast_global")
async def broadcast_choose(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    rows = await db.get_all_olympiads()
    if not rows:
        return await callback.answer("❌ Olimpiadalar yo'q", show_alert=True)
    buttons = [[InlineKeyboardButton(text=f"🏆 {o['name']}", callback_data=f"broadcast_{o['id']}")] for o in rows]
    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")])
    await callback.message.edit_text(
        "📢 Qaysi olimpiada ishtirokchilariga xabar yuborasiz?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("broadcast_"))
async def start_broadcast(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    oid = int(callback.data.split("_")[1])
    o = await db.get_olympiad(oid)
    await state.update_data(broadcast_oid=oid)
    await state.set_state(Broadcast.message_text)
    await callback.message.edit_text(
        f"📢 <b>{o['name']}</b> ishtirokchilariga xabar yozing:\n\n"
        f"(Barcha ✅ qabul qilingan ishtirokchilarga yuboriladi)",
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Broadcast.message_text)
async def send_broadcast(message: Message, state: FSMContext):
    data = await state.get_data()
    oid = data.get("broadcast_oid")
    tids = await db.get_accepted_telegram_ids(oid)
    sent = failed = 0
    for tid in tids:
        try:
            await message.bot.send_message(tid, f"📢 <b>E'lon:</b>\n\n{message.text}", parse_mode="HTML")
            sent += 1
        except Exception:
            failed += 1
    await state.clear()
    await message.answer(
        f"✅ Xabar yuborildi!\n\n📨 Yuborildi: {sent}\n❌ Xato: {failed}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Admin Panel", callback_data="admin_back")]
        ])
    )
