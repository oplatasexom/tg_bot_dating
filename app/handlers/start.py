from aiogram import Router, types
from aiogram.filters import Command
from sqlalchemy import select
from app.database.main_db import Sessionlocal
from app.database.models import User
from app.keybords.mein_min import get_main_menu_keyboard

start = Router()

@start.message(Command("start"))
async def cmd_start(message: types.Message):
    tg_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    async with Sessionlocal() as session:
        result = await session.execute(
            select(User).where(User.tg_id == tg_id)
        )
        user = result.scalar_one_or_none()
        
        if user is None:
            # Не зарегистрирован
            await message.answer(
                f"👋 Привет, {first_name}!\n\n"
                "Ты ещё не создал анкету.\n"
                "Давай сделаем это сейчас!\n\n"
                "📝 Нажми /register чтобы начать регистрацию"
            )
        else:
            # Зарегистрирован
            await message.answer(
                f"С возвращением, {first_name}! 👋\n\n"
                "Твоя анкета активна.\n\n"
                "🔍 Нажми /view ИЗМЕНИ ПОТОМ чтобы начать просмотр анкет\n"
                "✏️ Нажми /edit ИЗМЕНИ ПОТОМ   чтобы редактировать анкету",
                reply_markup=get_main_menu_keyboard()
            )