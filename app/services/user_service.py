from sqlalchemy import select, update, delete
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo


# ==================== ПОЛУЧЕНИЕ ДАННЫХ ====================

async def get_user(tg_id: int):
    """Получить пользователя по tg_id"""
    async with Sessionlocal() as session:
        result = await session.execute(
            select(User).where(User.tg_id == tg_id)
        )
        return result.scalar_one_or_none()


async def get_user_with_photo(tg_id: int):
    """Получить пользователя и его главное фото"""
    async with Sessionlocal() as session:
        user_result = await session.execute(
            select(User).where(User.tg_id == tg_id)
        )
        user = user_result.scalar_one_or_none()
        
        if not user:
            return None, None
        
        photo_result = await session.execute(
            select(Photo).where(
                Photo.user_tg_id == tg_id,
                Photo.is_main == True
            )
        )
        photo = photo_result.scalar_one_or_none()
        
        return user, photo


async def get_main_photo(tg_id: int):
    """Получить только главное фото"""
    async with Sessionlocal() as session:
        result = await session.execute(
            select(Photo).where(
                Photo.user_tg_id == tg_id,
                Photo.is_main == True
            )
        )
        return result.scalar_one_or_none()


async def user_exists(tg_id: int) -> bool:
    """Проверить существует ли пользователь"""
    user = await get_user(tg_id)
    return user is not None and user.is_registered


# ==================== СОЗДАНИЕ ====================

async def create_user(tg_id: int, username: str, first_name: str, 
                       city: str, gender: str, looking_for: str, 
                       bio: str, photo_file_id: str) -> bool:
    """Создать нового пользователя с фото"""
    try:
        async with Sessionlocal() as session:
            # Создаём пользователя
            user = User(
                tg_id=tg_id,
                username=username,
                first_name=first_name,
                city=city,
                gender=gender,
                looking_for=looking_for,
                bio=bio,
                is_registered=True,
                is_active=True
            )
            session.add(user)
            await session.flush()
            
            # Создаём фото
            photo = Photo(
                user_tg_id=tg_id,
                file_path=photo_file_id,
                is_main=True,
                position=0
            )
            session.add(photo)
            await session.commit()
            return True
    except Exception as e:
        print(f"Ошибка создания пользователя: {e}")
        return False


# ==================== ОБНОВЛЕНИЕ ====================

async def update_user_field(tg_id: int, field: str, value):
    """Универсальное обновление любого поля пользователя"""
    async with Sessionlocal() as session:
        await session.execute(
            update(User)
            .where(User.tg_id == tg_id)
            .values(**{field: value})
        )
        await session.commit()


async def update_user_city(tg_id: int, city: str):
    await update_user_field(tg_id, "city", city)


async def update_user_gender(tg_id: int, gender: str):
    await update_user_field(tg_id, "gender", gender)


async def update_user_looking_for(tg_id: int, looking_for: str):
    await update_user_field(tg_id, "looking_for", looking_for)


async def update_user_bio(tg_id: int, bio: str):
    await update_user_field(tg_id, "bio", bio)


async def update_user_photo(tg_id: int, telegram_file_id: str):
    """Обновить главное фото"""
    async with Sessionlocal() as session:
        await session.execute(
            update(Photo)
            .where(Photo.user_tg_id == tg_id, Photo.is_main == True)
            .values(file_path=telegram_file_id)
        )
        await session.commit()


# ==================== УДАЛЕНИЕ ====================

async def delete_user(tg_id: int):
    """Полностью удалить пользователя и все его фото"""
    async with Sessionlocal() as session:
        # Удаляем фото
        await session.execute(delete(Photo).where(Photo.user_tg_id == tg_id))
        # Удаляем пользователя
        await session.execute(delete(User).where(User.tg_id == tg_id))
        await session.commit()


# ==================== ПРОВЕРКИ ====================

async def is_registered(tg_id: int) -> bool:
    """Проверить зарегистрирован ли пользователь"""
    user = await get_user(tg_id)
    return user is not None and user.is_registered


async def validate_bio(bio: str) -> tuple[bool, str]:
    """Проверить валидность описания"""
    if len(bio) < 10:
        return False, "Описание слишком короткое (минимум 10 символов)"
    if len(bio) > 500:
        return False, "Описание слишком длинное (максимум 500 символов)"
    return True, ""


async def validate_city(city: str) -> tuple[bool, str]:
    """Проверить валидность города"""
    if len(city) < 2:
        return False, "Название города слишком короткое"
    return True, ""