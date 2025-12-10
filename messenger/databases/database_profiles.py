from sqlalchemy import Column, Integer, String, Date, JSON, text, Boolean, delete
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker

from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    password = Column(String, nullable=False)
    login = Column(String, nullable=False)
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)
    number = Column(String, nullable=False)
    
    
class UsersDB:
    def __init__(self, engine):
        self.async_session = sessionmaker(
            engine, expire_on_commit=False, class_=AsyncSession
        )

async def update(
        self,
        name: str,
        surname: str,
        login: str,
        password: str,
        number:str ) -> None:
        async with self.async_session() as session:
            async with session.begin():
                user = User(
                    name=name,
                    surname = surname,
                    login = login,
                    password = password,
                    number = number
                )
                session.add(user)
    

async def clear(
        self) -> None:
        async with self.async_session() as session:
            async with session.begin():
                await session.execute(delete(User))
