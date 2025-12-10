from sqlalchemy import Column, Integer, String, Date, JSON, text, Boolean, delete
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)
    secondname = Column(String, nullable=False)
    number = Column(String, nullable=False)
    
class UsersDB:
    def __init__(self, db_url: str = "sqlite+aiosqlite:///./users.db") -> None:
        self.engine = create_async_engine(db_url, echo=False, future=True)
        self.async_session = sessionmaker(
            self.engine, expire_on_commit=False, class_=AsyncSession
        )

    async def init_db(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def update(
        self,
        name: str,
        surname: str,
        secondname :str, 
        number:str
    ) -> None:
        async with self.async_session() as session:
            async with session.begin():
                user = User(
                    name=name,
                    surname = surname,
                    secondname = secondname, 
                    number = number
                )
                session.add(user)
    

    async def clear(
        self) -> None:
        async with self.async_session() as session:
            async with session.begin():
                await session.execute(delete(User))




