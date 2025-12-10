from fastapi import Query

from ..app_init import app
from ..utils import build_response, get_channel_with_verif, get_channels_with_verif
from ..logic import channels_statistics, channels_statistics_for_days
from ...databases import StatisticsDB

@app.get("/channels/get")
async def channels_get(channel_id: str = Query(...), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)
    
    if channel:
        data = await channels_statistics(channel, app.state.statistics_db)
        
        return build_response(success=True, data=data)
    else:
        return build_response(success=False, error="not found")

@app.get("/channels/get/all")
async def channels_get_all(api_key: str = Query(...)):
    channels = await get_channels_with_verif(api_key)
    
    if channels:
        data = {}
        for channel in channels:        
            channel_data = await channels_statistics(channel, app.state.statistics_db)
            data[channel.channel_id] = channel_data
        return build_response(success=True, data=data)
    else:
        return build_response(success=False, error="not found")

@app.get("/channels/avatar/get")
async def channels_avatar_get(channel_identifier: str = Query(...), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_identifier, api_key)
    
    if channel:
        return build_response(success=True, data={"avatar": channel.avatar})
    else:
        return build_response(success=False, error="not found")

@app.get("/channels/subs/get")
async def channels_subs_get(channel_id: str = Query(...), days_count: int = Query(...), extended: bool = Query(default=False), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)
    
    if channel:
        statistics_db: StatisticsDB = app.state.statistics_db
        
        data = await channels_statistics_for_days(channel_id, days_count, "subs", extended, statistics_db)
        return build_response(success=True, data=data)
    else:
        return build_response(success=False, error="not found")
    
@app.get("/channels/views/get")
async def channels_views_get(channel_id: str = Query(...), days_count: int = Query(...), extended: bool = Query(default=False), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)
    
    if channel:
        statistics_db = app.state.statistics_db
        
        data = await channels_statistics_for_days(channel_id, days_count, "views", extended, statistics_db)
        return build_response(success=True, data=data)
    else:
        return build_response(success=False, error="not found")
    