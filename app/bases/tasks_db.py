from sqlalchemy import Column, Integer, String, Date, JSON, text, Boolean, delete
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    taskname = Column(String, nullable=False)
    time = Column(String, nullable=False)
    
    
class TasksDB:
    def __init__(self, db_url: str = "sqlite+aiosqlite:///bases/tasks.db") -> None:
        self.engine = create_async_engine(db_url, echo=False, future=True)
        self.async_session = sessionmaker(
            self.engine, expire_on_commit=False, class_=AsyncSession
        )

    async def init_db(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def update(
        self,
        taskname: str,
        time: str
        
    ) -> None:
        async with self.async_session() as session:
            async with session.begin():
                user = Task(
                    taskname=taskname,
                    time = time
                    
                )
                session.add(user)
    

    async def clear(
        self) -> None:
        async with self.async_session() as session:
            async with session.begin():
                await session.execute(delete(Task))
