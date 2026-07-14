from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.database.main_db import create_tables
from app.web.routers import auth, ads, stats, config
import os



@asynccontextmanager
async def lifespan(app: FastAPI):
   
    print("=== Запуск приложения ===")
    
   
    await create_tables()
    print("✅ Таблицы созданы")
    
    print("=== Приложение готово к работе ===")
    
   
    yield
    
   
    print("=== Завершение приложения ===")
    
    print("✅ Ресурсы освобождены")



app = FastAPI(title="Dating Bot Admin Panel")



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




# Подключаем роутеры
app.include_router(auth.router)
app.include_router(ads.router)
app.include_router(stats.router)
app.include_router(config.router)

# Статические файлы
os.makedirs("app/web/static", exist_ok=True)
os.makedirs("app/web/uploads", exist_ok=True)

app.mount("/static", StaticFiles(directory="app/web/static"), name="static")
app.mount("/uploads", StaticFiles(directory="app/web/uploads"), name="uploads")


@app.get("/")
async def admin_panel():
    """Главная страница админки"""
    return FileResponse("app/web/static/index.html")


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}