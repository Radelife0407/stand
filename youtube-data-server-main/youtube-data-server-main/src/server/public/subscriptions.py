from fastapi import Query
from datetime import datetime

from ..app_init import app
from ..utils import build_response, public_verification, verification, get_username
from ...databases import ChannelsDB, StatisticsDB

@app.get("/subscriptions/get/all")
async def subscriptions_get_all(api_key: str = Query(...)):
    verification_type = await verification(api_key)
    channels_db: ChannelsDB = app.state.channels_db
    
    if verification_type == "admin":
        channels = await channels_db.get_all()
    else:
        username = await get_username(api_key)
        channels = await channels_db.get_all_by_username(username)
    
    return build_response(success=True, data=channels)

@app.post("/subscriptions/create")
async def subscriptions_create(channel_id: str = Query(...), api_key: str = Query(...)):    
    await public_verification(api_key)
    
    channels_db: ChannelsDB = app.state.channels_db
    channel = await channels_db.get_by_id(channel_id)
    
    if channel:
        return build_response(success=False, error="already exists") 
    
    username = await get_username(api_key)
    
    # channel_info = await get_channel(channel_id)
    channel_info = {"avatar": "avatar", "title": "title", "subscribers": 0, "views": 0, "video_count": 0}
    
    if channel_info.get('error'):
        return build_response(success=False, error=channel_info.get('error')) 
    
    avatar = channel_info.get('avatar')
    title = channel_info.get('title')
    
    await channels_db.update(channel_id, username=username, avatar=avatar, title=title)
    
    date = datetime.now().strftime("%d-%m-%Y")
    subscribers = channel_info.get('subscribers')
    views = channel_info.get('views')
    video_count = channel_info.get('video_count')
    
    statistics_db: StatisticsDB = app.state.statistics_db
    await statistics_db.update(channel_id, date, subscribers, views, video_count)
    
    return build_response(success=True)


@app.delete("/subscriptions/delete")
async def subscriptions_delete(channel_id: str = Query(...), api_key: str = Query(...)):
    await verification(api_key)
    
    channels_db: ChannelsDB = app.state.channels_db
    await channels_db.delete(channel_id)
    
    return build_response(success=True)