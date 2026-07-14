import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database.main_db import Sessionlocal
from app.database.models import AdminUser
from config.settings import settings
from passlib.context import CryptContext
from sqlalchemy import select

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_admin():
    username = settings.ADMIN_USERNAME
    password = settings.ADMIN_PASSWORD
    
    async with Sessionlocal() as session:
        ввввввввв
        result = await session.execute(select(AdminUser).where(AdminUser.username == username))
        existing = result.scalar_one_or_none()
        
        if existing:
            print(f"⚠️ Админ уже существует: {username} / {password}")
            return
        
        # Создаём админа
        admin = AdminUser(
            username=username,
            hashed_password=pwd_context.hash(password),
            is_super_admin=True
        )
        session.add(admin)
        await session.commit()
        print(f"✅ Админ создан!")
        print(f"   Логин: {username}")
        print(f"   Пароль: {password}")

if __name__ == "__main__":
    asyncio.run(create_admin())
