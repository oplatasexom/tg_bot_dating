from sqlalchemy import select, and_, not_
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo, Swipe
import random

from sqlalchemy import select, and_, not_


from app.database.main_db import Sessionlocal
from app.database.models import User, Photo, Swipe
import random

async def get_random_pair(current_user_id: int):
    """
    Возвращает двух случайных пользователей
    Возвращает: (user1, user2, photo1, photo2) или None
    """
    async with Sessionlocal() as session:
        # 1. Получаем текущего пользователя
        user_result = await session.execute(
            select(User).where(User.tg_id == current_user_id)
        )
        current_user = user_result.scalar_one_or_none()
        
        print(f"🔍 Текущий пользователь: {current_user.tg_id if current_user else 'None'}")
        
        if not current_user:
            print("❌ Текущий пользователь не найден")
            return None
        
        # 2. Получаем ID пользователей, которых уже оценивал текущий
        swiped_result = await session.execute(
            select(Swipe.to_user_id).where(Swipe.from_user_id == current_user_id)
        )
        swiped_ids = [row[0] for row in swiped_result.all()]
        
        print(f"🚫 Уже оценённые ID: {swiped_ids}")
        
        # 3. Исключаем себя и уже оценённых
        excluded_ids = [current_user_id] + swiped_ids
        print(f"🚫 Исключаем ID: {excluded_ids}")
        
        # 4. Получаем кандидатов (других пользователей)
        # Временно убираем фильтры по полу и городу для теста
        candidates_result = await session.execute(
            select(User).where(
                User.is_registered == True,
                User.is_active == True,
                User.tg_id.not_in(excluded_ids)
                # User.gender == current_user.looking_for,  # Временно убрано
                # User.city == current_user.city            # Временно убрано
            )
        )
        candidates_list = list(candidates_result.scalars().all())
        
        print(f"👥 Найдено кандидатов: {len(candidates_list)}")
        
        if len(candidates_list) < 2:
            print("❌ Недостаточно кандидатов")
            return None
        
        # 5. Выбираем двух случайных
        selected = random.sample(candidates_list, 2)
        user1, user2 = selected[0], selected[1]
        
        print(f"✅ Выбраны: user1={user1.tg_id}, user2={user2.tg_id}")
        
        # 6. Получаем их главные фото
        photo1_result = await session.execute(
            select(Photo).where(
                Photo.user_tg_id == user1.tg_id,
                Photo.is_main == True
            )
        )
        photo1 = photo1_result.scalar_one_or_none()
        
        photo2_result = await session.execute(
            select(Photo).where(
                Photo.user_tg_id == user2.tg_id,
                Photo.is_main == True
            )
        )
        photo2 = photo2_result.scalar_one_or_none()
        
        print(f"📸 photo1: {photo1.file_path if photo1 else 'None'}")
        print(f"📸 photo2: {photo2.file_path if photo2 else 'None'}")
        
        if not photo1 or not photo2:
            print("❌ Нет фото у кандидатов")
            return None
        
        return (user1, user2, photo1, photo2)

async def save_swipe(from_user_id: int, to_user_id: int, action: str):
    """Сохраняет действие пользователя (like/skip/dislike)"""
    async with Sessionlocal() as session:
        swipe = Swipe(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            action=action,
            is_seen=False
        )
        session.add(swipe)
        await session.commit()


async def check_match(user1_id: int, user2_id: int) -> bool:
    """Проверяет есть ли взаимный лайк"""
    async with Sessionlocal() as session:
        # Проверяем лайкнул ли user1 пользователя user2
        result1 = await session.execute(
            select(Swipe).where(
                Swipe.from_user_id == user1_id,
                Swipe.to_user_id == user2_id,
                Swipe.action == "like"
            )
        )
        
        # Проверяем лайкнул ли user2 пользователя user1
        result2 = await session.execute(
            select(Swipe).where(
                Swipe.from_user_id == user2_id,
                Swipe.to_user_id == user1_id,
                Swipe.action == "like"
            )
        )
        
        return result1.scalar_one_or_none() and result2.scalar_one_or_none()