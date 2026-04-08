from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from states.admin_states import AddOlympiad, EditOlympiad
from keyboards.admin_kb import (
    olympiad_list_kb, olympiad_detail_kb, subjects_kb,
    categories_kb, edit_olympiad_kb, confirm_delete_kb
)
from config import ADMIN_IDS, AVAILABLE_SUBJECTS, AVAILABLE_CATEGORIES
import db
import json

router = Router()


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS

def back_kb(cb): return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 Orqaga", callback_data=cb)]])


# ─── CREATE ───────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "admin_create")
async def start_create(callback: CallbackQuery, state: FSMContext):
    print(f"DEBUG: admin_create triggered by {callback.from_user.id}")
    await state.set_state(AddOlympiad.name)
    await callback.message.edit_text("📌 <b>Olimpiada nomini</b> kiriting:", parse_mode="HTML")
    await callback.answer()


@router.message(AddOlympiad.name)
async def add_name(message: Message, state: FSMContext):
    print(f"DEBUG: add_name triggered: {message.text}")
    await state.update_data(name=message.text)
    await message.answer("📅 <b>Sanani</b> kiriting (masalan: 10-aprel 2026):", parse_mode="HTML")
    await state.set_state(AddOlympiad.date)


@router.message(AddOlympiad.date)
async def add_date(message: Message, state: FSMContext):
    print(f"DEBUG: add_date triggered: {message.text}")
    await state.update_data(date=message.text)
    await message.answer("💰 <b>Narxini</b> kiriting (so'mda, faqat raqam):", parse_mode="HTML")
    await state.set_state(AddOlympiad.price)


@router.message(AddOlympiad.price)
async def add_price(message: Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("❗ Faqat raqam kiriting!")
    await state.update_data(price=int(message.text))
    await message.answer("📍 <b>Lokatsiyani</b> kiriting (masalan: Chilonzor, 3-uy):", parse_mode="HTML")
    await state.set_state(AddOlympiad.location)


@router.message(AddOlympiad.location)
async def add_location(message: Message, state: FSMContext):
    await state.update_data(location=message.text)
    await message.answer("👥 <b>Limitni</b> kiriting (0 = cheksiz):", parse_mode="HTML")
    await state.set_state(AddOlympiad.limit)


@router.message(AddOlympiad.limit)
async def add_limit(message: Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("❗ Faqat raqam kiriting!")
    await state.update_data(limit=int(message.text), sel_subjects=[])
    await message.answer(
        "📚 <b>Fanlarni tanlang</b> (bir nechta mumkin):",
        reply_markup=subjects_kb(AVAILABLE_SUBJECTS, []),
        parse_mode="HTML"
    )
    await state.set_state(AddOlympiad.subjects)


@router.callback_query(AddOlympiad.subjects, F.data.startswith("asubj_"))
async def toggle_subject(callback: CallbackQuery, state: FSMContext):
    val = callback.data[6:]
    if val == "done":
        data = await state.get_data()
        if not data.get("sel_subjects"):
            return await callback.answer("❗ Kamida 1 ta fan tanlang!", show_alert=True)
        await state.update_data(sel_categories=[])
        await callback.message.edit_text(
            "🎯 <b>Kategoriyalarni tanlang:</b>",
            reply_markup=categories_kb(AVAILABLE_CATEGORIES, []),
            parse_mode="HTML"
        )
        await state.set_state(AddOlympiad.categories)
    else:
        data = await state.get_data()
        sel = data.get("sel_subjects", [])
        sel.remove(val) if val in sel else sel.append(val)
        await state.update_data(sel_subjects=sel)
        await callback.message.edit_reply_markup(reply_markup=subjects_kb(AVAILABLE_SUBJECTS, sel))
    await callback.answer()


@router.callback_query(AddOlympiad.categories, F.data.startswith("acat_"))
async def toggle_category(callback: CallbackQuery, state: FSMContext):
    val = callback.data[5:]
    if val == "done":
        data = await state.get_data()
        sel_cats = data.get("sel_categories", [])
        if not sel_cats:
            return await callback.answer("❗ Kamida 1 ta kategoriya tanlang!", show_alert=True)
        oid = await db.create_olympiad(
            name=data["name"], date=data["date"], price=data["price"],
            location=data["location"], limit_count=data["limit"],
            subjects=data["sel_subjects"], categories=sel_cats
        )
        await state.clear()
        await callback.message.edit_text(
            f"✅ <b>Olimpiada yaratildi!</b>\n\n"
            f"🏆 {data['name']}\n📅 {data['date']}\n📍 {data['location']}\n"
            f"💰 {data['price']:,} so'm\n👥 Limit: {data['limit'] or '∞'}\n"
            f"📚 {', '.join(data['sel_subjects'])}\n🎯 {', '.join(sel_cats)}",
            reply_markup=olympiad_detail_kb(oid),
            parse_mode="HTML"
        )
        await callback.answer("✅ Yaratildi!")
    else:
        data = await state.get_data()
        sel = data.get("sel_categories", [])
        sel.remove(val) if val in sel else sel.append(val)
        await state.update_data(sel_categories=sel)
        await callback.message.edit_reply_markup(reply_markup=categories_kb(AVAILABLE_CATEGORIES, sel))
        await callback.answer()


# ─── LIST ─────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "admin_list")
async def show_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    rows = await db.get_all_olympiads()
    if not rows:
        return await callback.message.edit_text(
            "📋 Hozircha olimpiadalar yo'q.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="➕ Yaratish", callback_data="admin_create")]
            ])
        )
    text = "📋 <b>Olimpiadalar:</b>\n\n"
    for o in rows:
        s = await db.get_statistics(o['id'])
        text += f"🏆 <b>{o['name']}</b>\n📅 {o['date']} | 📍 {o['location']}\n💰 {int(o['price']):,} so'm | 👥 {s['accepted']}/{o['limit_count'] or '∞'}\n\n"
    await callback.message.edit_text(text, reply_markup=olympiad_list_kb(rows), parse_mode="HTML")
    await callback.answer()


# ─── DETAIL ───────────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("olympiad_detail_"))
async def olympiad_detail(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    oid = int(callback.data.split("_")[-1])
    o = await db.get_olympiad(oid)
    if not o: return await callback.answer("❌ Topilmadi", show_alert=True)
    s = await db.get_statistics(oid)
    subj = json.loads(o['subjects']) if o['subjects'] else []
    cats = json.loads(o['categories']) if o['categories'] else []
    text = (
        f"📊 <b>{o['name']}</b>\n\n"
        f"📅 Sana: {o['date']}\n📍 Joy: {o['location']}\n"
        f"💰 Narx: {int(o['price']):,} so'm\n👥 Limit: {o['limit_count'] or '∞'}\n"
        f"📚 Fanlar: {', '.join(subj)}\n🎯 Kategoriyalar: {', '.join(cats)}\n\n"
        f"📈 Jami: {s['total']} | ✅ {s['accepted']} | ❌ {s['rejected']} | 📉 Qolgan: {s['remaining']}"
    )
    await callback.message.edit_text(text, reply_markup=olympiad_detail_kb(oid), parse_mode="HTML")
    await callback.answer()


# ─── STATS ────────────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("stats_"))
async def show_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    oid = int(callback.data.split("_")[1])
    o = await db.get_olympiad(oid)
    s = await db.get_statistics(oid)
    text = (
        f"📈 <b>Statistika — {o['name']}</b>\n\n"
        f"👥 Jami ishtirokchilar: {s['total']}\n"
        f"✅ Qabul qilingan: {s['accepted']}\n"
        f"❌ Rad etilgan: {s['rejected']}\n"
        f"📉 Qolgan joy: {s['remaining']}"
    )
    await callback.message.edit_text(text, reply_markup=back_kb(f"olympiad_detail_{oid}"), parse_mode="HTML")
    await callback.answer()


# ─── DELETE ───────────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("delete_olympiad_"))
async def delete_confirm(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    oid = int(callback.data.split("_")[-1])
    o = await db.get_olympiad(oid)
    await callback.message.edit_text(
        f"🗑 <b>{o['name']}</b>ni o'chirishni tasdiqlaysizmi?\n⚠️ Barcha ishtirokchilar ham o'chadi!",
        reply_markup=confirm_delete_kb(oid), parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_del_"))
async def do_delete(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    oid = int(callback.data.split("_")[-1])
    await db.delete_olympiad(oid)
    await callback.message.edit_text(
        "✅ Olimpiada o'chirildi!",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📋 Ro'yxatga", callback_data="admin_list")]
        ])
    )
    await callback.answer("✅ O'chirildi")


# ─── EDIT ─────────────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("edit_olympiad_"))
async def edit_start(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    oid = int(callback.data.split("_")[-1])
    await callback.message.edit_text(
        "✏️ <b>Qaysi maydonni o'zgartirish?</b>",
        reply_markup=edit_olympiad_kb(oid), parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("ef_"))
async def edit_field(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    _, _, oid_str, field = callback.data.split("_", 3)
    oid = int(oid_str)
    labels = {"name": "📌 Yangi nom", "date": "📅 Yangi sana", "price": "💰 Yangi narx (raqam)",
              "location": "📍 Yangi lokatsiya", "limit_count": "👥 Yangi limit (0=∞)"}
    await state.update_data(edit_oid=oid, edit_field=field)
    await state.set_state(EditOlympiad.value)
    await callback.message.edit_text(f"{labels.get(field, field)}ni kiriting:", parse_mode="HTML")
    await callback.answer()


@router.message(EditOlympiad.value)
async def do_edit(message: Message, state: FSMContext):
    data = await state.get_data()
    oid, field = data["edit_oid"], data["edit_field"]
    value = message.text
    if field in ("price", "limit_count"):
        if not value.isdigit():
            return await message.answer("❗ Faqat raqam kiriting!")
        value = int(value)
    await db.update_olympiad(oid, **{field: value})
    await state.clear()
    await message.answer("✅ Yangilandi!", reply_markup=back_kb(f"olympiad_detail_{oid}"))


# ─── EXPORT ───────────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("export_"))
async def export_excel(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return await callback.answer("❌ Ruxsat yo'q")
    oid = int(callback.data.split("_")[1])
    o = await db.get_olympiad(oid)
    participants = await db.get_all_participants_for_export(oid)
    if not participants:
        return await callback.answer("❌ Ishtirokchilar yo'q", show_alert=True)

    import openpyxl, io
    from aiogram.types import BufferedInputFile

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ishtirokchilar"
    ws.append(["#", "Ism", "Telefon", "Maktab", "Fan", "Kategoriya", "Status", "Sana"])
    for i, p in enumerate(participants, 1):
        ws.append([
            i, p['full_name'], p['phone'], p['school'],
            p['subject'], p['category'], p['status'],
            str(p['created_at'])[:10] if p['created_at'] else ""
        ])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    file = BufferedInputFile(buf.read(), filename=f"{o['name']}_ishtirokchilar.xlsx")
    await callback.message.answer_document(file, caption=f"📥 <b>{o['name']}</b> — Ishtirokchilar ro'yxati", parse_mode="HTML")
    await callback.answer("✅ Export tayyor!")
