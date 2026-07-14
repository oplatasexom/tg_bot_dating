from aiogram import Router, types, F
from aiogram.filters import Command
from sqlalchemy import select
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo
from app.keybords.mein_min import get_main_menu_keyboard
from app.services.user_service import get_user_with_photo
from app.utils.gender_utils import gender_to_text, looking_to_text

router_menu = Router()

@router_menu.message(F.text == "👤 Аккаунт")
async def account_menu(message: types.Message):
    """Обработка кнопки Аккаунт"""
    tg_id = message.from_user.id
    
    user, photo = await get_user_with_photo(tg_id)
    
    if not user or not user.is_registered:
        await message.answer(
            "❌ Вы ещё не зарегистрированы!\n\n"
            "📝 Нажмите /register чтобы создать анкету",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    gender_text = gender_to_text(user.gender)
    looking_text = looking_to_text(user.looking_for)
    
    # Формируем текст
    text = (
        f"👤 <b>Аккаунт</b>\n\n"
        f"Привет, {user.first_name or user.username}!\n\n"
        f"<b>Краткая информация:</b>\n"
        f"📍 Город: {user.city}\n"
        f"🚻 Пол: {gender_text}\n"
        f"🎯 Ищет: {looking_text}\n"
        f"📖 О себе: {user.bio[:100]}...\n\n"
        f"<b>Доступные команды:</b>\n"
        f"✏️ /edit_profile - Редактировать\n"
        f"🔍 /view - Начать просмотр\n\n"
        f"Используйте кнопки меню ниже 👇"
    )
    
    # Отправляем фото с текстом в одном сообщении
    if photo and photo.file_path:
        await message.answer_photo(
            photo=photo.file_path,
            caption=text,
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard()
        )
    else:
        await message.answer(
            text,
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard()
        )