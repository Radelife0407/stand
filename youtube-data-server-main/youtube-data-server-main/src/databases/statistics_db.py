from datetime import datetime

from sqlalchemy import Column, Integer, String, func, select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker

from .database_base import Base

class Statistic(Base):
    __tablename__ = "statistics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    channel_id = Column(String, nullable=False)
    created_at = Column(String, nullable=False)
    subscribers = Column(Integer, nullable=False)
    views = Column(Integer, nullable=False)
    video_count = Column(Integer, nullable=False)
    earnings = Column(String, nullable=True)
  
class StatisticsDB:
    def __init__(self, engine):
        self.async_session = sessionmaker(
            engine, expire_on_commit=False, class_=AsyncSession
        )

    async def update(
        self,
        channel_id: str,
        created_at: str,
        subscribers: int,
        views: int,
        video_count: int
    ) -> None:
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(Statistic)
                                               .where(Statistic.channel_id == channel_id)
                                               .where(Statistic.created_at == created_at))
                statistic_obj = result.scalar_one_or_none()

                if statistic_obj:
                    statistic_obj.subscribers = subscribers
                    statistic_obj.views = views
                    statistic_obj.video_count = video_count
                else:
                    statistic = Statistic(
                        channel_id=channel_id,
                        created_at=created_at,
                        subscribers=subscribers,
                        views=views,
                        video_count=video_count
                    )
                    session.add(statistic)
                
    async def update_earnings(self, channel_id: str, created_at: str, earnings: str):
        async with self.async_session() as session:
            async with session.begin():
                result = await session.execute(select(Statistic)
                                               .where(Statistic.channel_id == channel_id)
                                               .where(Statistic.created_at == created_at))
                statistic_obj = result.scalar_one_or_none()

                if statistic_obj:
                    statistic_obj.earnings = earnings
    
    async def get_statistics(self, channel_id: str) -> list[Statistic]:
        async with self.async_session() as session:
            async with session.begin():
                formatted_date = (
                    func.substr(Statistic.created_at, 7, 4) + '-' +  
                    func.substr(Statistic.created_at, 4, 2) + '-' + 
                    func.substr(Statistic.created_at, 1, 2)        
                )
                
                result = await session.execute(select(Statistic)
                                               .where(Statistic.channel_id == channel_id)
                                               .order_by(desc(formatted_date))
                                               .limit(34))
                statistics = result.scalars().all() 
                
                return statistics
            
    async def statistics_for_days(self, channel_id: str, days_count: int) -> list[Statistic]:
        async with self.async_session() as session:
            async with session.begin():
                formatted_date = (
                    func.substr(Statistic.created_at, 7, 4) + '-' +  
                    func.substr(Statistic.created_at, 4, 2) + '-' + 
                    func.substr(Statistic.created_at, 1, 2)        
                )
                
                result = await session.execute(select(Statistic)
                                               .where(Statistic.channel_id == channel_id)
                                               .order_by(desc(formatted_date))
                                               .limit(days_count+4))
                statistics = result.scalars().all() 

                return statistics
        
    async def earnings_period(self, channel_id: str, days_count: int) -> list[Statistic]:
        async with self.async_session() as session:
            async with session.begin():
                formatted_date = (
                    func.substr(Statistic.created_at, 7, 4) + '-' +  
                    func.substr(Statistic.created_at, 4, 2) + '-' + 
                    func.substr(Statistic.created_at, 1, 2)        
                )
                
                result = await session.execute(select(Statistic)
                                               .where(Statistic.channel_id == channel_id)
                                               .order_by(desc(formatted_date))
                                               .limit(days_count+4))
                statistics = result.scalars().all() 

                return statistics
        
    async def statistics_between(self, channel_id: str, start_date: str, finish_date: str) -> list[Statistic]:
        async with self.async_session() as session:
            async with session.begin():

                formatted_date = (
                    func.substr(Statistic.created_at, 7, 4) + '-' +  
                    func.substr(Statistic.created_at, 4, 2) + '-' + 
                    func.substr(Statistic.created_at, 1, 2)        
                )

                result = await session.execute(
                    select(Statistic)
                    .where(
                        Statistic.channel_id == channel_id,
                        formatted_date >= start_date,
                        formatted_date <= finish_date
                    )
                    .order_by(desc(formatted_date))
                )
                
                statistics = result.scalars().all()
                return statistics