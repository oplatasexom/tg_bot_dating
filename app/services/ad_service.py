import random
import json
import time
from datetime import datetime
from sqlalchemy import select
from app.database.main_db import Sessionlocal
from app.database.models import Ad, AdImpression, AdConfig, User
from app.services.redis_cient import get_redis


async def get_random_ad() -> Ad | None:
    """Взвешенный выбор рекламы"""
    async with Sessionlocal() as session:
        result = await session.execute(
            select(Ad).where(Ad.is_active == True)
        )
        ads = list(result.scalars().all())
        
        if not ads:
            return None
        
        total_weight = sum(ad.weight for ad in ads)
        random_point = random.randint(1, total_weight)
        
        cumulative = 0
        for ad in ads:
            cumulative += ad.weight
            if random_point <= cumulative:
                return ad
        
        return ads[0]


async def should_show_ad(user_tg_id: int) -> bool:
    """Проверить, нужно ли показывать рекламу"""
    redis = await get_redis()
    
    # 1. Проверка премиум-подписки
  
        
    
    # 2. Получить настройки
    async with Sessionlocal() as session:
        config = await session.execute(select(AdConfig))
        config = config.scalar_one_or_none()
        
        if not config or not config.is_enabled:
            return False
        
        interval = config.ad_interval
    
    # 3. Счётчик просмотров с последней рекламы
    key = f"user_views_since_ad:{user_tg_id}"
    views_since_ad = await redis.get(key)
    views_since_ad = int(views_since_ad) if views_since_ad else 0
    
    return views_since_ad >= interval


async def increment_view_counter(user_tg_id: int):
    """Увеличить счётчик просмотров"""
    redis = await get_redis()
    key = f"user_views_since_ad:{user_tg_id}"
    await redis.incr(key)


async def reset_ad_counter(user_tg_id: int):
    """Сбросить счётчик после показа рекламы"""
    redis = await get_redis()
    await redis.delete(f"user_views_since_ad:{user_tg_id}")
    await redis.setex(f"last_ad_shown:{user_tg_id}", 3600, str(time.time()))


async def get_ad_config() -> dict:
    """Получить настройки рекламы (с кешем)"""
    redis = await get_redis()
    
    cached = await redis.get("ad_config")
    if cached:
        return json.loads(cached)
    
    async with Sessionlocal() as session:
        config = await session.execute(select(AdConfig))
        config = config.scalar_one_or_none()
        
        if not config:
            config = AdConfig()
            session.add(config)
            await session.commit()
        
        result = {
            "ad_interval": config.ad_interval,
            "cooldown_seconds": config.cooldown_seconds,
            "is_enabled": config.is_enabled
        }
        
        await redis.setex("ad_config", 300, json.dumps(result))
        return result


async def record_ad_impression(ad_id: int, user_tg_id: int, clicked: bool = False):
    """Записать показ рекламы"""
    async with Sessionlocal() as session:
        impression = AdImpression(
            ad_id=ad_id,
            user_tg_id=user_tg_id,
            clicked=clicked
        )
        session.add(impression)
        
        # Обновляем счётчик показов
        ad = await session.execute(select(Ad).where(Ad.id == ad_id))
        ad = ad.scalar_one()
        if ad:
            ad.views = (ad.views or 0) + 1
        
        await session.commit()
    
    await reset_ad_counter(user_tg_id)