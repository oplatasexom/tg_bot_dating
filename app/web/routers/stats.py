from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from app.database.main_db import Sessionlocal
from app.database.models import Ad, AdImpression
from app.web.routers.auth import get_current_user

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/")
async def get_stats(current_user = Depends(get_current_user)):
    """Общая статистика"""
    async with Sessionlocal() as session:
        total_impressions = await session.execute(
            select(func.count()).select_from(AdImpression)
        )
        total_impressions = total_impressions.scalar() or 0
        
        total_clicks = await session.execute(
            select(func.count()).select_from(AdImpression)
            .where(AdImpression.clicked == True)
        )
        total_clicks = total_clicks.scalar() or 0
        
        active_ads = await session.execute(
            select(func.count()).select_from(Ad)
            .where(Ad.is_active == True)
        )
        active_ads = active_ads.scalar() or 0
        
        return {
            "total_impressions": total_impressions,
            "clicks": total_clicks,
            "ctr": round(total_clicks / total_impressions * 100, 2) if total_impressions > 0 else 0,
            "active_ads": active_ads
        }


@router.get("/daily")
async def get_daily_stats(current_user = Depends(get_current_user)):
    """Статистика по дням"""
    async with Sessionlocal() as session:
        daily = await session.execute(
            select(
                func.date(AdImpression.shown_at).label("date"),
                func.count().label("count")
            )
            .select_from(AdImpression)
            .group_by(func.date(AdImpression.shown_at))
            .order_by(func.date(AdImpression.shown_at).desc())
            .limit(30)
        )
        
        return [
            {"date": str(row.date), "count": row.count}
            for row in daily
        ]