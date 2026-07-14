from aiogram import F, Router, types
from aiogram.filters import Command
from sqlalchemy import delete, select
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo
from app.keybords.mein_min import get_main_menu_keyboard



router_delete=Router()




@router_delete.message(Command("delete"))
async def delete_profile_from_menu(message: types.Message):
    """Удаление профиля через текстовую команду"""
    tg_id = message.from_user.id
    
    async with Sessionlocal() as session:
        # Проверяем существует ли пользователь
        result = await session.execute(
            select(User).where(User.tg_id == tg_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            await message.answer(
                "❌ Вы не зарегистрированы!\n"
                "Нажмите /register чтобы создать анкету"
            )
            return
        
        # Удаляем фото
        await session.execute(
            delete(Photo).where(Photo.user_tg_id == tg_id)
        )
        
        # Удаляем пользователя
        await session.execute(
            delete(User).where(User.tg_id == tg_id)
        )
        
        await session.commit()
    
    await message.answer(
        "✅ <b>Ваш профиль удалён!</b>\n\n"
        "Все данные удалены.\n\n"
        "Если захотите вернуться, нажмите /register",
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )