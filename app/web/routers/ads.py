from fastapi import APIRouter, HTTPException, Depends, File, UploadFile, Form
from sqlalchemy import select, delete
from app.database.main_db import Sessionlocal
from app.database.models import Ad, AdImpression
from app.web.routers.auth import get_current_user
import uuid
import aiofiles
import os

router = APIRouter(prefix="/api/ads", tags=["ads"])

UPLOAD_DIR = "app/web/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/")
async def get_all_ads(current_user = Depends(get_current_user)):
    """Получить все объявления"""
    async with Sessionlocal() as session:
        result = await session.execute(select(Ad).order_by(Ad.weight.desc()))
        ads = result.scalars().all()
        
        return [
            {
                "id": ad.id,
                "name": ad.name,
                "media_type": ad.media_type,
                "media_file_id": ad.media_file_id,
                "caption": ad.caption,
                "link_url": ad.link_url,
                "button_text": ad.button_text,
                "weight": ad.weight,
                "is_active": ad.is_active,
                "views": ad.views or 0,
                "clicks": ad.clicks or 0,
                "created_at": ad.created_at.isoformat() if ad.created_at else None
            }
            for ad in ads
        ]


@router.post("/")
async def create_ad(
    name: str = Form(None),
    media_type: str = Form(...),
    caption: str = Form(None),
    link_url: str = Form(None),
    button_text: str = Form(None),
    weight: int = Form(1),
    file: UploadFile = File(None),
    current_user = Depends(get_current_user)
):
    """Создать новое объявление"""
    
    media_file_id = None
    
    if file:
        file_ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
        filename = f"{uuid.uuid4()}.{file_ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        
        async with aiofiles.open(filepath, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        media_file_id = filename
    
    async with Sessionlocal() as session:
        ad = Ad(
            name=name or f"Реклама {media_type}",
            media_type=media_type,
            media_file_id=media_file_id,
            caption=caption,
            link_url=link_url,
            button_text=button_text,
            weight=weight,
            is_active=True
        )
        session.add(ad)
        await session.commit()
        await session.refresh(ad)
        
        return {"success": True, "id": ad.id}


@router.put("/{ad_id}")
async def update_ad(
    ad_id: int,
    name: str = Form(None),
    caption: str = Form(None),
    link_url: str = Form(None),
    button_text: str = Form(None),
    weight: int = Form(None),
    is_active: bool = Form(None),
    current_user = Depends(get_current_user)
):
    """Обновить объявление"""
    async with Sessionlocal() as session:
        result = await session.execute(select(Ad).where(Ad.id == ad_id))
        ad = result.scalar_one_or_none()
        
        if not ad:
            raise HTTPException(status_code=404, detail="Ad not found")
        
        if name is not None:
            ad.name = name
        if caption is not None:
            ad.caption = caption
        if link_url is not None:
            ad.link_url = link_url
        if button_text is not None:
            ad.button_text = button_text
        if weight is not None:
            ad.weight = weight
        if is_active is not None:
            ad.is_active = is_active
        
        await session.commit()
        return {"success": True}


@router.delete("/{ad_id}")
async def delete_ad(ad_id: int, current_user = Depends(get_current_user)):
    """Удалить объявление"""
    async with Sessionlocal() as session:
        await session.execute(delete(Ad).where(Ad.id == ad_id))
        await session.commit()
        return {"success": True}


@router.post("/{ad_id}/upload")
async def upload_ad_media(
    ad_id: int,
    file: UploadFile = File(...),
    current_user = Depends(get_current_user)
):
    """Загрузить медиа для объявления"""
    file_ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"{uuid.uuid4()}.{file_ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    async with aiofiles.open(filepath, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    async with Sessionlocal() as session:
        result = await session.execute(select(Ad).where(Ad.id == ad_id))
        ad = result.scalar_one_or_none()
        
        if not ad:
            raise HTTPException(status_code=404, detail="Ad not found")
        
        ad.media_file_id = filename
        await session.commit()
        
        return {"success": True, "file_id": filename}