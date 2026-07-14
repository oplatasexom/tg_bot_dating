import asyncio
from sqlalchemy import select
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo

async def check():
    async with Sessionlocal() as session:
        # Получаем всех пользователей
        users = await session.execute(select(User))
        for user in users.scalars():
            print(f"\n👤 {user.first_name} (tg_id: {user.tg_id})")
            
            # Получаем фото
            photos = await session.execute(
                select(Photo).where(Photo.user_tg_id == user.tg_id)
            )
            for photo in photos.scalars():
                print(f"   📸 file_id: {photo.file_path[:50]}...")

asyncio.run(check())