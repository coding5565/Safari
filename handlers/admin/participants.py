from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from keyboards.admin_kb import participants_list_kb, participant_detail_kb
from config import ADMIN_IDS
import db

router = Router()
PAGE_SIZE = 10


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


@router.callback_query(F.data.startswith("parts_"))
async def show_participants(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    parts = callback.data.split("_")
    oid, page = int(parts[1]), int(parts[2])
    total = await db.get_participants_count(oid)
    rows = await db.get_participants(oid, offset=page * PAGE_SIZE, limit=PAGE_SIZE)
    o = await db.get_olympiad(oid)

    if not rows:
        await callback.message.edit_text(
            f"👥 <b>{o['name']}</b>\n\nHali ishtirokchilar yo'q.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"olympiad_detail_{oid}")]
            ]),
            parse_mode="HTML"
        )
        return await callback.answer()

    text = f"👥 <b>{o['name']} — Ishtirokchilar</b>\n📊 Sahifa {page + 1} | Jami: {total}\n\n"
    for i, p in enumerate(rows, start=page * PAGE_SIZE + 1):
        icon = "✅" if p['status'] == 'accepted' else "❌"
        text += f"{i}. {icon} {p['full_name']}\n"

    await callback.message.edit_text(
        text,
        reply_markup=participants_list_kb(oid, rows, page, total, PAGE_SIZE),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("part_detail_"))
async def participant_detail(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    pid = int(callback.data.split("_")[-1])
    p = await db.get_participant(pid)
    if not p: return await callback.answer("❌ Topilmadi", show_alert=True)

    status_map = {"accepted": "✅ Qabul qilingan", "rejected": "❌ Rad etilgan", "pending": "⏳ Kutilmoqda"}
    text = (
        f"👤 <b>{p['full_name']}</b>\n\n"
        f"📞 Tel: {p['phone']}\n"
        f"🏫 Maktab: {p['school']}\n"
        f"📚 Fan: {p['subject']}\n"
        f"🎯 Kategoriya: {p['category']}\n"
        f"📊 Status: {status_map.get(p['status'], p['status'])}\n"
        f"📅 Sana: {str(p['created_at'])[:10] if p['created_at'] else '—'}"
    )
    await callback.message.edit_text(
        text,
        reply_markup=participant_detail_kb(p['olympiad_id']),
        parse_mode="HTML"
    )
    await callback.answer()
