import asyncio
from sqlalchemy import delete
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo

# ============================================
# ВСТАВЬ СВОИ РЕАЛЬНЫЕ FILE_ID (полученные от бота)
# ============================================
FILE_ID_1 =  "AgACAgIAAxkBAAEq12pqMv867vsl1BNGmGirqr0veaB6BgACoh9rGxG-mEk9Lml7WB9A5AEAAwIAA3MAAzwE"
FILE_ID_2 =  "AgACAgIAAxkBAAEq125qMv9DGRANJ2skCCWKNkKlZQEPAgACiR1rG4xqmEksZpLgmSaW8AEAAwIAA3MAAzwE"

# ID для новых тестовых пользователей
NEW_USER_ID_1 = 7777777710
NEW_USER_ID_2 = 777777779

async def replace_users():
    async with Sessionlocal() as session:   
        # 1. Удаляем старых тестовых пользователей (999999991, 999999992)
        print("🗑 Удаляем старых тестовых пользователей...")
        
        await session.execute(
            delete(Photo).where(Photo.user_tg_id.in_([777777777, 777777778]))
        )
        await session.execute(
            delete(User).where(User.tg_id.in_([777777777, 777777778]))
        )
        
        # 2. Создаём новых пользователей
        print("✅ Создаём новых пользователей...")
        
        # Пользователь 1
        user1 = User(
            tg_id=NEW_USER_ID_1,
            username="anna_new",
            first_name="Анна",
            city="Москва",
            gender="female",
            looking_for="male",
            bio="Люблю гулять и котиков!",
            is_registered=True,
            is_active=True
        )
        session.add(user1)
        
        # Пользователь 2
        user2 = User(
            tg_id=NEW_USER_ID_2,
            username="maria_new",
            first_name="Мария",
            city="Москва",
            gender="female",
            looking_for="male",
            bio="Обожаю путешествия и кино",
            is_registered=True,
            is_active=True
        )
        session.add(user2)
        
        await session.flush()
        
        # 3. Добавляем фото для новых пользователей
        print("📸 Добавляем фото...")
        
        photo1 = Photo(
            user_tg_id=NEW_USER_ID_1,
            file_path=FILE_ID_1,
            is_main=True,
            position=0
        )
        session.add(photo1)
        
        photo2 = Photo(
            user_tg_id=NEW_USER_ID_2,
            file_path=FILE_ID_2,
            is_main=True,
            position=0
        )
        session.add(photo2)
        
        await session.commit()
        
        print("\n✅ ГОТОВО!")
        print(f"   - Пользователь {NEW_USER_ID_1} (Анна) с фото")
        print(f"   - Пользователь {NEW_USER_ID_2} (Мария) с фото")
        print(f"   - Старые тестовые пользователи удалены")

async def check_result():
    """Проверка результата"""
    from sqlalchemy import select
    
    async with Sessionlocal() as session:
        users = await session.execute(select(User).where(User.tg_id.in_([NEW_USER_ID_1, NEW_USER_ID_2])))
        users_list = list(users.scalars().all())
        
        print("\n📊 Проверка:")
        for user in users_list:
            photos = await session.execute(select(Photo).where(Photo.user_tg_id == user.tg_id))
            photos_list = list(photos.scalars().all())
            print(f"   👤 {user.first_name} ({user.tg_id}) - {len(photos_list)} фото")

if __name__ == "__main__":
    asyncio.run(replace_users())
    asyncio.run(check_result())




  