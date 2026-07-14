from typing import AsyncGenerator
from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine,async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from config.settings import settings

engine=create_async_engine(settings.DATABASE_URL)

Sessionlocal=async_sessionmaker(autocommit=False,autoflush=False,expire_on_commit=False,bind=engine)

class Model(DeclarativeBase):
    metadata=MetaData()

async def create_tables():
    # https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html#synopsis-core
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.create_all)

async def delete_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.drop_all)

async def close_db():
    await engine.dispose()




async def get_db() -> AsyncGenerator[AsyncSession, None]:
    db = Sessionlocal()
    try:
        yield db
    finally:
        await db.close()