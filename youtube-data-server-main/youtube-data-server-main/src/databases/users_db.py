from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker

from .database_base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String, nullable=False)
    api_key = Column(String, nullable=False)
    
    def to_dict(self):
        return {"username": self.username, "api_key": self.api_key}
    
class UsersDB:
    def __init__(self, engine):
        self.async_session = sessionmaker(
            engine, expire_on_commit=False, class_=AsyncSession
        )

    async def update(
        self,
        username: str,
        api_key: str
    ) -> None:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(User).where(User.username == username))
                user_obj = result.scalar_one_or_none()

                if not user_obj:
                    user = User(
                        username=username,
                        api_key=api_key
                    )
                    session.add(user)

    async def delete(
        self,
        username
    ) -> None:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(User).where(User.username == username))
                user_obj = result.scalar_one_or_none()

                if user_obj:
                    await session.delete(user_obj)
                    
    async def get_all(self) -> list[dict]:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(User))
                users = result.scalars().all() 

                return [user.to_dict() for user in users]
        
    async def get_api_keys(self) -> list[str]:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(User))
                users = result.scalars().all() 

                return [user.api_key for user in users]
            
    async def get_username(self, api_key: str) -> str:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(User).where(User.api_key == api_key))
                user = result.scalar_one_or_none()

                return user.username