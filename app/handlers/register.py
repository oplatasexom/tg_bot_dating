from app.keybords.mein_min import get_main_menu_keyboard
from app.keybords.register_kb import get_bio_keyboard, get_city_keyboard, get_gender_keyboard, get_looking_for_keyboard
from app.services.user_service import create_user, validate_bio, validate_city
from app.states.register import RegistrationStates
from app.utils.decorater import require_not_registered
from app.utils.gender_utils import text_to_gender, text_to_looking
from aiogram import Router
from aiogram import F, Router, types
from aiogram.filters import Command 
from sqlalchemy import select
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove
from aiogram.types import Message
from app.services.location_service import get_city_from_coordinates


# ==================== НАЧАЛО РЕГИСТРАЦИИ ====================


router_register=Router()



@router_register.message(Command("register"))
@require_not_registered  # ← Одна строка вместо проверки!
async def cmd_register(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "📝 **Давай создадим анкету!**\n\n"
        "Шаг 1 из 5: Введите ваш город:",
        reply_markup=get_city_keyboard(),
        parse_mode="Markdown"
    )
    await state.set_state(RegistrationStates.waiting_for_city)


# ==================== ШАГ 1: ГОРОД ====================

@router_register.message(RegistrationStates.waiting_for_city, F.text)
async def process_city(message: types.Message, state: FSMContext):
    city = message.text.strip()
    
    if city == "❌ Отмена":
        await state.clear()
        await message.answer("❌ Регистрация отменена")
        return
    
    # Валидация через сервис
    is_valid, error = await validate_city(city)
    if not is_valid:
        await message.answer(f"❌ {error}\nПопробуйте ещё раз:")
        return
    
    await state.update_data(city=city)
    await message.answer(
        f"📍 Город: {city}\n\nШаг 2 из 5: Ваш пол?",
        reply_markup=get_gender_keyboard()
    )
    await state.set_state(RegistrationStates.waiting_for_gender)


# ==================== ШАГ 2: ПОЛ ====================

@router_register.message(RegistrationStates.waiting_for_gender, F.text)
async def process_gender(message: types.Message, state: FSMContext):
    gender_text = message.text.strip()
    
    if gender_text == "❌ Отмена":
        await state.clear()
        await message.answer("❌ Регистрация отменена")
        return
    
    gender = text_to_gender(gender_text)  # ← Используем утилиту
    if not gender:
        await message.answer("❌ Выберите пол из кнопок")
        return
    
    await state.update_data(gender=gender)
    await message.answer(
        f"🚻 Пол: {gender_text}\n\nШаг 3 из 5: Кого ищете?",
        reply_markup=get_looking_for_keyboard()
    )
    await state.set_state(RegistrationStates.waiting_for_looking_for)


# ==================== ШАГ 3: КОГО ИЩЕТ ====================

@router_register.message(RegistrationStates.waiting_for_looking_for, F.text)
async def process_looking_for(message: types.Message, state: FSMContext):
    looking_text = message.text.strip()
    
    if looking_text == "❌ Отмена":
        await state.clear()
        await message.answer("❌ Регистрация отменена")
        return
    
    looking_for = text_to_looking(looking_text)  # ← Используем утилиту
    if not looking_for:
        await message.answer("❌ Выберите из кнопок")
        return
    
    await state.update_data(looking_for=looking_for)
    await message.answer(
        f"🎯 Ищет: {looking_text}\n\n"
        "Шаг 4 из 5: Отправьте ваше лучшее фото:",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(RegistrationStates.waiting_for_photo)


# ==================== ШАГ 4: ФОТО ====================

@router_register.message(RegistrationStates.waiting_for_photo, F.photo)
async def process_photo(message: types.Message, state: FSMContext):
    photo = message.photo[-1]
    await state.update_data(photo_file_id=photo.file_id)
    
    await message.answer(
        "📸 Фото сохранено!\n\n"
        "Шаг 5 из 5: Расскажите о себе (10-500 символов):",
        reply_markup=get_bio_keyboard()
    )
    await state.set_state(RegistrationStates.waiting_for_bio)


# ==================== ШАГ 5: BIO И СОХРАНЕНИЕ ====================

@router_register.message(RegistrationStates.waiting_for_bio, F.text)
async def process_bio(message: types.Message, state: FSMContext):
    bio = message.text.strip()
    
    if bio == "❌ Отмена":
        await state.clear()
        await message.answer("❌ Регистрация отменена")
        return
    
    # Валидация через сервис
    is_valid, error = await validate_bio(bio)
    if not is_valid:
        await message.answer(f"❌ {error}\nПопробуйте ещё раз:")
        return
    
    await state.update_data(bio=bio)
    data = await state.get_data()
    
    # СОЗДАНИЕ ЧЕРЕЗ СЕРВИС (одна строка!)
    success = await create_user(
        tg_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        city=data['city'],
        gender=data['gender'],
        looking_for=data['looking_for'],
        bio=data['bio'],
        photo_file_id=data['photo_file_id']
    )
    
    await state.clear()
    
    if success:
        await message.answer(
            f"✅ Анкета создана!\n\n"
            f"📍 Город: {data['city']}\n"
            f"📖 О себе: {data['bio'][:100]}...\n\n"
            f"Используйте кнопки меню",
            reply_markup=get_main_menu_keyboard()
        )
    else:
        await message.answer("❌ Ошибка при создании анкеты. Попробуйте позже.")







@router_register.message(RegistrationStates.waiting_for_city, F.location)
async def process_location(message: Message, state: FSMContext):
    """Обработка геолокации для автоматического определения города"""
    
    # Получаем координаты
    latitude = message.location.latitude
    longitude = message.location.longitude
    
    # Определяем город по координатам
    city = await get_city_from_coordinates(latitude, longitude)
    
    if not city:
        await message.answer(
            "❌ Не удалось определить город по геолокации.\n"
            "Пожалуйста, введи название города вручную."
        )
        return
    
    # Сохраняем город
    await state.update_data(city=city)
    
    await message.answer(
        f"📍 Определён город: {city}\n\n"
        "Шаг 2 из 5: Твой пол?",
        reply_markup=get_gender_keyboard(),
        parse_mode="Markdown"
    )
    await state.set_state(RegistrationStates.waiting_for_gender)


@router_register.message(RegistrationStates.waiting_for_city, F.text)
async def process_city_text(message: Message, state: FSMContext):
    """Обработка ручного ввода города (существующая функция)"""
    city = message.text.strip()
    
    if city == "❌ Отмена регистрации":
        await state.clear()
        await message.answer(
            "❌ Регистрация отменена.",
            reply_markup=ReplyKeyboardRemove()
        )
        return
    
    # Проверка на длину
    if len(city) < 2:
        await message.answer(
            "❌ Название города слишком короткое.\n"
            "Пожалуйста, введи полное название города."
        )
        return
    
    # Сохраняем город
    await state.update_data(city=city)
    
    await message.answer(
        f"📍 Город: {city}\n\n"
        "Шаг 2 из 5: Твой пол?",
        reply_markup=get_gender_keyboard(),
        parse_mode="Markdown"
    )
    await state.set_state(RegistrationStates.waiting_for_gender)