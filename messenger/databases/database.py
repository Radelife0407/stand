from sqlalchemy import Column, Integer, String, Date, JSON, text, Boolean, delete
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker


Base = declarative_base()

async def init_db(db_url="sqlite+aiosqlite:///res/data.db"):
    engine = create_async_engine(db_url, echo=False, future=True)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    return engine




