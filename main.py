import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
from config.settings import settings
from app.database.main_db import create_tables, close_db
from app.services.redis_cient import init_redis, close_redis
from app.handlers.start import start
from app.handlers.edit_profile import router
from app.handlers.delete import router_delete
from app.handlers.register import router_register
from app.handlers.menu import router_menu
from app.handlers.view import router_view
from app.handlers.help import router_help

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def set_bot_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="register", description="Создать анкету"),
        BotCommand(command="view", description="Начать просмотр"),
        BotCommand(command="profile", description="Моя анкета"),
        BotCommand(command="edit_profile", description="Редактировать анкету"),
        BotCommand(command="help", description="Помощь"),
    ]
    await bot.set_my_commands(commands)

async def main():
    logger.info("🚀 Запуск бота...")
    
    # Инициализация БД
    await create_tables()
    
    # Инициализация Redis
    await init_redis()
    
    # Инициализация бота
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()
    
    # Установка команд
    await set_bot_commands(bot)
    
    # Подключаем хендлеры
    dp.include_router(start)
    dp.include_router(router)
    dp.include_router(router_delete)
    dp.include_router(router_register)
    dp.include_router(router_menu)
    dp.include_router(router_view)
    dp.include_router(router_help)
    
    # Запускаем бота
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("✅ Бот запущен и готов к работе!")
    
    try:
        await dp.start_polling(bot)
    finally:
        await close_db()
        await close_redis()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())









  