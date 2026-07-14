from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy import select, update
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo
from app.keybords.mein_min import get_main_menu_keyboard
from app.keybords.edit_kb import (
    get_edit_menu_keyboard, get_cancel_keyboard,
    get_gender_keyboard, get_looking_for_keyboard
)
from app.states.register import EditProfileStates

router = Router()


# ==================== НАЧАЛО РЕДАКТИРОВАНИЯ ====================

@router.message(Command("edit_profile"))
@router.message(F.text == "✏️ Редактировать")
async def start_edit(message: types.Message, state: FSMContext):
    """Начать редактирование - показываем кнопки 1-5"""
    tg_id = message.from_user.id
    
    async with Sessionlocal() as session:
        result = await session.execute(
            select(User).where(User.tg_id == tg_id)
        )
        user = result.scalar_one_or_none()
        
        if not user or not user.is_registered:
            await message.answer(
                "❌ Вы не зарегистрированы!\n"
                "Нажмите /register чтобы создать анкету"
            )
            return
    
    # ВАЖНО: Устанавливаем состояние waiting_for_choice
    await state.set_state(EditProfileStates.waiting_for_choice)
    
    # ВАЖНО: Показываем клавиатуру с цифрами 1-5
    await message.answer(
        "✏️ <b>Редактирование профиля</b>\n\n"
        "Выберите, что хотите изменить:\n\n"
        "1️⃣ Город\n"
        "2️⃣ Мой пол\n"
        "3️⃣ Кого ищу\n"
        "4️⃣ Фото\n"
        "5️⃣ Описание\n\n"
        "❌ Отмена - выйти",
        parse_mode="HTML",
        reply_markup=get_edit_menu_keyboard()  # ← КЛАВИАТУРА С ЦИФРАМИ!
    )


# ==================== ОБРАБОТКА КНОПОК 1-5 ====================

@router.message(EditProfileStates.waiting_for_choice)
async def handle_edit_choice(message: types.Message, state: FSMContext):
    """Обработка выбора пункта меню (кнопки 1-5)"""
    choice = message.text.strip()
    
    if choice == "❌ Отмена":
        await state.clear()
        await message.answer(
            "❌ Редактирование отменено",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    # 1️⃣ Город
    if choice == "1️⃣ Город":
        await state.set_state(EditProfileStates.waiting_for_city)
        await message.answer(
            "🏙️ <b>Изменение города</b>\n\n"
            "Введите новый город:",
            parse_mode="HTML",
            reply_markup=get_cancel_keyboard()
        )
    
    # 2️⃣ Мой пол
    elif choice == "2️⃣ Мой пол":
        await state.set_state(EditProfileStates.waiting_for_gender)
        await message.answer(
            "🚻 <b>Изменение пола</b>\n\n"
            "Выберите ваш пол:",
            parse_mode="HTML",
            reply_markup=get_gender_keyboard()
        )
    
    # 3️⃣ Кого ищу
    elif choice == "3️⃣ Кого ищу":
        await state.set_state(EditProfileStates.waiting_for_looking_for)
        await message.answer(
            "🎯 <b>Изменение предпочтений</b>\n\n"
            "Кого вы хотите найти?",
            parse_mode="HTML",
            reply_markup=get_looking_for_keyboard()
        )
    
    # 4️⃣ Фото
    elif choice == "4️⃣ Фото":
        await state.set_state(EditProfileStates.waiting_for_photo)
        await message.answer(
            "📸 <b>Изменение фото</b>\n\n"
            "Отправьте новое главное фото:",
            parse_mode="HTML",
            reply_markup=get_cancel_keyboard()
        )
    
    # 5️⃣ Описание
    elif choice == "5️⃣ Описание":
        await state.set_state(EditProfileStates.waiting_for_bio)
        await message.answer(
            "📝 <b>Изменение описания</b>\n\n"
            "Введите новое описание (от 10 до 500 символов):",
            parse_mode="HTML",
            reply_markup=get_cancel_keyboard()
        )
    
    else:
        await message.answer(
            "❌ Пожалуйста, выберите пункт из меню (1-5):",
            reply_markup=get_edit_menu_keyboard()
        )


# ==================== ИЗМЕНЕНИЕ ГОРОДА ====================

@router.message(EditProfileStates.waiting_for_city)
async def edit_city(message: types.Message, state: FSMContext):
    text = message.text.strip()
    
    if text == "🔙 Назад":
        await start_edit(message, state)  # Возврат к кнопкам 1-5
        return
    
    if text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "❌ Редактирование отменено",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    if len(text) < 2:
        await message.answer("❌ Слишком короткое название. Попробуйте ещё раз:")
        return
    
    tg_id = message.from_user.id
    
    async with Sessionlocal() as session:
        await session.execute(
            update(User).where(User.tg_id == tg_id).values(city=text)
        )
        await session.commit()
    
    await state.clear()
    await message.answer(
        f"✅ Город изменён на: {text}",
        reply_markup=get_main_menu_keyboard()
    )


# ==================== ИЗМЕНЕНИЕ ПОЛА ====================

@router.message(EditProfileStates.waiting_for_gender)
async def edit_gender(message: types.Message, state: FSMContext):
    text = message.text.strip()
    
    if text == "🔙 Назад":
        await start_edit(message, state)
        return
    
    if text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "❌ Редактирование отменено",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    gender_map = {
        "👨 Мужской": "male",
        "👩 Женский": "female",
        "🌈 Другой": "other"
    }
    
    if text not in gender_map:
        await message.answer("❌ Выберите пол из кнопок:", reply_markup=get_gender_keyboard())
        return
    
    tg_id = message.from_user.id
    
    async with Sessionlocal() as session:
        await session.execute(
            update(User).where(User.tg_id == tg_id).values(gender=gender_map[text])
        )
        await session.commit()
    
    await state.clear()
    await message.answer(
        f"✅ Пол изменён на: {text}",
        reply_markup=get_main_menu_keyboard()
    )


# ==================== ИЗМЕНЕНИЕ ПРЕДПОЧТЕНИЙ ====================

@router.message(EditProfileStates.waiting_for_looking_for)
async def edit_looking_for(message: types.Message, state: FSMContext):
    text = message.text.strip()
    
    if text == "🔙 Назад":
        await start_edit(message, state)
        return
    
    if text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "❌ Редактирование отменено",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    looking_map = {
        "👨 Мужчин": "male",
        "👩 Женщин": "female",
        "🌈 Всех": "other"
    }
    
    if text not in looking_map:
        await message.answer("❌ Выберите из кнопок:", reply_markup=get_looking_for_keyboard())
        return
    
    tg_id = message.from_user.id
    
    async with Sessionlocal() as session:
        await session.execute(
            update(User).where(User.tg_id == tg_id).values(looking_for=looking_map[text])
        )
        await session.commit()
    
    await state.clear()
    await message.answer(
        f"✅ Предпочтения изменены: ищу {text}",
        reply_markup=get_main_menu_keyboard()
    )


# ==================== ИЗМЕНЕНИЕ ФОТО ====================

@router.message(EditProfileStates.waiting_for_photo, F.photo)
async def edit_photo(message: types.Message, state: FSMContext):
    tg_id = message.from_user.id
    photo = message.photo[-1]
    
    async with Sessionlocal() as session:
        await session.execute(
            update(Photo)
            .where(Photo.user_tg_id == tg_id, Photo.is_main == True)
            .values(file_path=photo.file_id)
        )
        await session.commit()
    
    await state.clear()
    await message.answer(
        "✅ Фото обновлено!",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(EditProfileStates.waiting_for_photo, F.text)
async def edit_photo_invalid(message: types.Message, state: FSMContext):
    text = message.text.strip()
    
    if text == "🔙 Назад":
        await start_edit(message, state)
        return
    
    if text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "❌ Редактирование отменено",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    await message.answer("❌ Отправьте фото или нажмите '🔙 Назад'")


# ==================== ИЗМЕНЕНИЕ ОПИСАНИЯ ====================

@router.message(EditProfileStates.waiting_for_bio, F.text)
async def edit_bio(message: types.Message, state: FSMContext):
    bio = message.text.strip()
    
    if bio == "🔙 Назад":
        await start_edit(message, state)
        return
    
    if bio == "❌ Отмена":
        await state.clear()
        await message.answer(
            "❌ Редактирование отменено",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    if len(bio) < 10:
        await message.answer("❌ Слишком коротко (минимум 10 символов):")
        return
    
    if len(bio) > 500:
        await message.answer("❌ Слишком длинно (максимум 500 символов):")
        return
    
    tg_id = message.from_user.id
    
    async with Sessionlocal() as session:
        await session.execute(
            update(User).where(User.tg_id == tg_id).values(bio=bio)
        )
        await session.commit()
    
    await state.clear()
    await message.answer(
        f"✅ Описание обновлено!",
        reply_markup=get_main_menu_keyboard()
    )