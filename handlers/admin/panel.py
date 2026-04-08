from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from keyboards.admin_kb import admin_main_kb
from config import ADMIN_IDS

router = Router()


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("❌ Sizda admin huquqi yo'q.")
    await message.answer(
        "👨‍💼 <b>Admin Panel</b>\n\nQuyidagi amallardan birini tanlang:",
        reply_markup=admin_main_kb(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_back")
async def go_back(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ Ruxsat yo'q")
    await callback.message.edit_text(
        "👨‍💼 <b>Admin Panel</b>\n\nQuyidagi amallardan birini tanlang:",
        reply_markup=admin_main_kb(),
        parse_mode="HTML"
    )
    await callback.answer()
