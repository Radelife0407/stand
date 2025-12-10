from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker

from .database_base import Base

class Channel(Base):
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String, nullable=False)
    channel_id = Column(String, nullable=False)
    avatar = Column(String, nullable=False)
    title = Column(String, nullable=False)
    
    def to_dict(self):
        return {"username": self.username, "channel_id": self.channel_id, "avatar": self.avatar, "title": self.title}
    
class ChannelsDB:
    def __init__(self, engine):
        self.async_session = sessionmaker(
            engine, expire_on_commit=False, class_=AsyncSession
        )

    async def update(
        self,
        channel_id: str,
        username: str = "",
        avatar: str = "",
        title: str = ""
    ) -> None:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(Channel).where(Channel.channel_id == channel_id))
                channel_obj = result.scalar_one_or_none()

                if channel_obj:
                    channel_obj.avatar = avatar
                    channel_obj.title = title
                else:
                    channel = Channel(
                        username=username,
                        channel_id=channel_id,
                        avatar=avatar,
                        title=title
                    )
                    session.add(channel)

    async def delete(
        self,
        channel_id
    ) -> None:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(Channel).where(Channel.channel_id == channel_id))
                channel_obj = result.scalar_one_or_none()

                if channel_obj:
                    await session.delete(channel_obj)

    async def get_channel(self, channel_id: str, username: str = None) -> dict:
        async with self.async_session() as session:
            async with session.begin():
                if username:
                    result = await session.execute(select(Channel)
                                                   .where(Channel.channel_id == channel_id)
                                                   .where(Channel.username == username))
                    channel = result.scalar_one_or_none()
                else:
                    result = await session.execute(select(Channel).where(Channel.channel_id == channel_id))
                    channel = result.scalar_one_or_none()
                
                if channel:
                    return channel
                else:
                    return {}

    async def get_channels(self, username: str = None) -> list[Channel]:
        async with self.async_session() as session:
            async with session.begin():
                if username:
                    result = await session.execute(select(Channel)
                                                   .where(Channel.username == username))
                    channels = result.scalars().all() 
                else:
                    result = await session.execute(select(Channel))
                    channels = result.scalars().all() 
                
                if channels:
                    return channels
                else:
                    return []

    
    
    async def get_by_id(self, channel_id: str):
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(Channel).where(Channel.channel_id == channel_id))
                channel = result.scalar_one_or_none()
    
                return channel
 
    async def get_all_by_username(self, username: str) -> list[dict]:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(Channel).where(Channel.username == username))
                channels = result.scalars().all() 

                return [channel.to_dict() for channel in channels]

    async def get_all(self) -> list[dict]:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(Channel))
                channels = result.scalars().all() 

                return [channel.to_dict() for channel in channels]

    async def get_all_channel_ids(self) -> list[dict]:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(Channel))
                channels = result.scalars().all() 

                return [channel.to_dict().get('channel_id') for channel in channels]
    