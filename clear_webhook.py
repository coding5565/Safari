import asyncio
from aiogram import Bot
from config import TOKEN

async def delete_webhook():
    bot = Bot(token=TOKEN)
    await bot.delete_webhook(drop_pending_updates=True)
    await bot.session.close()
    print("Webhook deleted and pending updates dropped.")

if __name__ == "__main__":
    asyncio.run(delete_webhook())
