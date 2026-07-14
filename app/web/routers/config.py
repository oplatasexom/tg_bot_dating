from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from app.database.main_db import Sessionlocal
from app.database.models import AdConfig
from app.web.routers.auth import get_current_user
import json
from app.services.redis_cient import get_redis

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("/")
async def get_config(current_user = Depends(get_current_user)):
    """Получить настройки рекламы"""
    async with Sessionlocal() as session:
        result = await session.execute(select(AdConfig))
        config = result.scalar_one_or_none()
        
        if not config:
            config = AdConfig()
            session.add(config)
            await session.commit()
        
        return {
            "ad_interval": config.ad_interval,
            "cooldown_seconds": config.cooldown_seconds,
            "is_enabled": config.is_enabled
        }


@router.put("/")
async def update_config(
    ad_interval: int = None,
    cooldown_seconds: int = None,
    is_enabled: bool = None,
    current_user = Depends(get_current_user)
):
    """Обновить настройки рекламы"""
    async with Sessionlocal() as session:
        result = await session.execute(select(AdConfig))
        config = result.scalar_one_or_none()
        
        if not config:
            config = AdConfig()
            session.add(config)
        
        if ad_interval is not None:
            config.ad_interval = ad_interval
        if cooldown_seconds is not None:
            config.cooldown_seconds = cooldown_seconds
        if is_enabled is not None:
            config.is_enabled = is_enabled
        
        await session.commit()
        
        # Пропускаем Redis (настройки уже сохранены в БД)
        return {"success": True}