from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states.user_states import Registration
from keyboards.user_kb import subject_kb, category_kb, phone_kb, remove_kb, confirm_kb, back_to_main_kb, olympiad_select_kb
import db
import json

router = Router()


@router.callback_query(F.data.startswith("reg_oly_"))
async def reg_start(callback: CallbackQuery, state: FSMContext):
    oid = int(callback.data.split("_")[-1])
    already = await db.check_already_registered(callback.from_user.id, oid)
    if already:
        return await callback.answer("❗ Siz bu olimpiadaga allaqachon ro'yxatdan o'tgansiz!", show_alert=True)

    o = await db.get_olympiad(oid)
    subjects = json.loads(o['subjects']) if o['subjects'] else []
    if not subjects:
        return await callback.answer("❌ Bu olimpiadada fanlar belgilanmagan.", show_alert=True)

    await state.update_data(olympiad_id=oid, olympiad_name=o['name'], olympiad_loc=o['location'],
                            olympiad_date=o['date'], olympiad_price=int(o['price']), sel_subjects=[])
    await state.set_state(Registration.subject)
    await callback.message.edit_text(
        f"🏆 <b>{o['name']}</b>\n\n📚 Qaysi fandan ishtirok etmoqchisiz?\n(Bir nechta tanlash mumkin)",
        reply_markup=subject_kb(subjects, []),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(Registration.subject, F.data.startswith("usubj_"))
async def toggle_subject(callback: CallbackQuery, state: FSMContext):
    val = callback.data[6:]
    data = await state.get_data()
    oid = data["olympiad_id"]
    o = await db.get_olympiad(oid)
    subjects = json.loads(o['subjects']) if o['subjects'] else []

    if val == "done":
        sel = data.get("sel_subjects", [])
        if not sel:
            return await callback.answer("❗ Kamida 1 ta fan tanlang!", show_alert=True)
        cats = json.loads(o['categories']) if o['categories'] else []
        await state.set_state(Registration.category)
        await callback.message.edit_text(
            "🎯 <b>Kategoriyangizni tanlang:</b>",
            reply_markup=category_kb(cats),
            parse_mode="HTML"
        )
    else:
        sel = data.get("sel_subjects", [])
        sel.remove(val) if val in sel else sel.append(val)
        await state.update_data(sel_subjects=sel)
        await callback.message.edit_reply_markup(reply_markup=subject_kb(subjects, sel))
    await callback.answer()


@router.callback_query(Registration.category, F.data.startswith("ucat_"))
async def choose_category(callback: CallbackQuery, state: FSMContext):
    cat = callback.data[5:]
    await state.update_data(category=cat)
    await state.set_state(Registration.full_name)
    await callback.message.edit_text(
        "✍️ <b>To'liq ismingizni kiriting:</b>\n(Familiya Ism Otasining ismi)",
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Registration.full_name)
async def get_fullname(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text)
    await state.set_state(Registration.phone)
    await message.answer("📞 <b>Telefon raqamingizni ulashing:</b>", reply_markup=phone_kb(), parse_mode="HTML")


@router.message(Registration.phone, F.contact)
async def get_phone_contact(message: Message, state: FSMContext):
    await state.update_data(phone=message.contact.phone_number)
    await state.set_state(Registration.school)
    await message.answer("🏫 <b>Maktabingizni kiriting</b> (masalan: 21-maktab):", reply_markup=remove_kb(), parse_mode="HTML")


@router.message(Registration.phone, F.text)
async def get_phone_text(message: Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await state.set_state(Registration.school)
    await message.answer("🏫 <b>Maktabingizni kiriting</b> (masalan: 21-maktab):", reply_markup=remove_kb(), parse_mode="HTML")


@router.message(Registration.school)
async def get_school(message: Message, state: FSMContext):
    await state.update_data(school=message.text)
    await state.set_state(Registration.confirm)
    data = await state.get_data()
    preview = (
        f"📋 <b>Ma'lumotlaringizni tekshiring:</b>\n\n"
        f"🏆 Olimpiada: {data['olympiad_name']}\n"
        f"👤 Ism: {data['full_name']}\n"
        f"📞 Tel: {data['phone']}\n"
        f"🏫 Maktab: {data['school']}\n"
        f"📚 Fan: {', '.join(data.get('sel_subjects', []))}\n"
        f"🎯 Kategoriya: {data['category']}\n\n"
        f"Ma'lumotlar to'g'rimi?"
    )
    await message.answer(preview, reply_markup=confirm_kb(), parse_mode="HTML")


@router.callback_query(Registration.confirm, F.data == "confirm_reg")
async def confirm_reg(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    oid = data["olympiad_id"]
    pid, status = await db.create_participant(
        telegram_id=callback.from_user.id,
        full_name=data["full_name"],
        phone=data["phone"],
        school=data["school"],
        subject=", ".join(data.get("sel_subjects", [])),
        category=data["category"],
        olympiad_id=oid
    )
    await state.clear()

    if status == "accepted":
        text = (
            f"🎉 <b>Tabriklaymiz!</b>\n\n"
            f"Siz <b>{data['olympiad_name']}</b> olimpiadasiga muvaffaqiyatli ro'yxatdan o'tdingiz!\n\n"
            f"📍 Manzil: {data['olympiad_loc']}\n"
            f"📅 Sana: {data['olympiad_date']}\n"
            f"💰 To'lov: {data['olympiad_price']:,} so'm\n\n"
            f"✅ Status: <b>Qabul qilindi</b>"
        )
    else:
        text = (
            f"😔 <b>Afsus!</b>\n\n"
            f"<b>{data['olympiad_name']}</b> olimpiadasida joy qolmadi.\n\n"
            f"❌ Status: <b>Rad etildi</b>\n\n"
            f"Keyingi olimpiadada sizni kutamiz! 🙏"
        )
    await callback.message.edit_text(text, reply_markup=back_to_main_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(Registration.confirm, F.data == "restart_reg")
async def restart_reg(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    rows = await db.get_all_olympiads()
    await callback.message.edit_text(
        "🔄 <b>Boshidan boshlaylik!</b>\nQaysi olimpiadaga ro'yxatdan o'tmoqchisiz?",
        reply_markup=olympiad_select_kb(rows),
        parse_mode="HTML"
    )
    await callback.answer()
