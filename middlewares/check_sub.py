from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from keyboards.user_kb import subscribe_kb
from config import REQUIRED_CHANNELS, ADMIN_IDS

class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Any], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        
        # Skip check for admins
        if user_id in ADMIN_IDS:
            return await handler(event, data)

        # Skip check for the subscription check button itself to avoid infinite loop
        if isinstance(event, CallbackQuery) and event.data == "check_subscription":
            return await handler(event, data)

        bot = data['bot']
        not_subscribed = []

        for channel in REQUIRED_CHANNELS:
            try:
                member = await bot.get_chat_member(chat_id=channel, user_id=user_id)
                if member.status in ["left", "kicked"]:
                    not_subscribed.append(channel)
            except Exception as e:
                # If bot is not admin in the channel, it might fail. 
                # For now, we assume the bot has access or we skip.
                print(f"Error checking subscription for {channel}: {e}")
                continue

        if not_subscribed:
            text = "❌ <b>Botdan foydalanish uchun quyidagi kanallarga a'zo bo'lishingiz kerak:</b>"
            markup = subscribe_kb(not_subscribed)
            
            if isinstance(event, Message):
                await event.answer(text, reply_markup=markup, parse_mode="HTML")
            elif isinstance(event, CallbackQuery):
                await event.message.answer(text, reply_markup=markup, parse_mode="HTML")
                await event.answer()
            return

        return await handler(event, data)
