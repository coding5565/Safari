from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def admin_main_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Olimpiada yaratish", callback_data="admin_create")],
        [InlineKeyboardButton(text="📋 Olimpiadalar ro'yxati", callback_data="admin_list")],
        [InlineKeyboardButton(text="📢 Xabar yuborish", callback_data="admin_broadcast_global")],
    ])


def olympiad_list_kb(olympiads):
    buttons = [
        [InlineKeyboardButton(text=f"🏆 {o['name']} | 📅 {o['date']}", callback_data=f"olympiad_detail_{o['id']}")]
        for o in olympiads
    ]
    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def olympiad_detail_kb(oid):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Ishtirokchilar", callback_data=f"parts_{oid}_0")],
        [InlineKeyboardButton(text="📈 Statistika", callback_data=f"stats_{oid}")],
        [InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"edit_olympiad_{oid}")],
        [InlineKeyboardButton(text="📢 Xabar yuborish", callback_data=f"broadcast_{oid}")],
        [InlineKeyboardButton(text="📥 Export (Excel)", callback_data=f"export_{oid}")],
        [InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"delete_olympiad_{oid}")],
        [InlineKeyboardButton(text="🔙 Ro'yxatga qaytish", callback_data="admin_list")],
    ])


def participants_list_kb(oid, participants, page, total, page_size=10):
    buttons = []
    for p in participants:
        icon = "✅" if p['status'] == 'accepted' else "❌"
        buttons.append([InlineKeyboardButton(
            text=f"{icon} {p['full_name']}",
            callback_data=f"part_detail_{p['id']}"
        )])
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"parts_{oid}_{page - 1}"))
    if (page + 1) * page_size < total:
        nav.append(InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"parts_{oid}_{page + 1}"))
    if nav:
        buttons.append(nav)
    buttons.append([InlineKeyboardButton(text="🔙 Olimpiadaga", callback_data=f"olympiad_detail_{oid}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def participant_detail_kb(oid):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Ro'yxatga", callback_data=f"parts_{oid}_0")],
    ])


def edit_olympiad_kb(oid):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📌 Nomi", callback_data=f"ef_{oid}_name")],
        [InlineKeyboardButton(text="📅 Sana", callback_data=f"ef_{oid}_date")],
        [InlineKeyboardButton(text="💰 Narx", callback_data=f"ef_{oid}_price")],
        [InlineKeyboardButton(text="📍 Lokatsiya", callback_data=f"ef_{oid}_location")],
        [InlineKeyboardButton(text="👥 Limit", callback_data=f"ef_{oid}_limit_count")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"olympiad_detail_{oid}")],
    ])


def subjects_kb(all_subjects, selected):
    buttons = [
        [InlineKeyboardButton(
            text=f"{'✅ ' if s in selected else ''}{s}",
            callback_data=f"asubj_{s}"
        )] for s in all_subjects
    ]
    buttons.append([InlineKeyboardButton(text="✔️ Tayyor", callback_data="asubj_done")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def categories_kb(all_cats, selected):
    buttons = [
        [InlineKeyboardButton(
            text=f"{'✅ ' if c in selected else ''}{c}",
            callback_data=f"acat_{c}"
        )] for c in all_cats
    ]
    buttons.append([InlineKeyboardButton(text="✔️ Tayyor", callback_data="acat_done")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_delete_kb(oid):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Ha, o'chir", callback_data=f"confirm_del_{oid}"),
        InlineKeyboardButton(text="❌ Yo'q", callback_data=f"olympiad_detail_{oid}"),
    ]])
