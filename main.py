import asyncio
import os
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import TOKEN
import db

from handlers.admin import panel, olympiad, participants, broadcast
from handlers.user import start, register
from middlewares.check_sub import SubscriptionMiddleware


async def handle(request):
    return web.Response(text="Bot is running!")


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"Web server started on port {port}")


async def on_startup():
    await db.init_db()
    print("Database initialized")


async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Register middleware
    dp.message.middleware(SubscriptionMiddleware())
    dp.callback_query.middleware(SubscriptionMiddleware())

    # Admin routers (register before user to avoid conflicts)
    dp.include_router(panel.router)
    dp.include_router(olympiad.router)
    dp.include_router(participants.router)
    dp.include_router(broadcast.router)

    # User routers
    dp.include_router(start.router)
    dp.include_router(register.router)

    await on_startup()
    
    # Start web server for Render
    await start_web_server()
    
    print("Bot ishga tushdi! Ctrl+C - to'xtatish uchun.")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
