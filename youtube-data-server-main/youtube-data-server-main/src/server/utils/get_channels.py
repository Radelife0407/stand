from ..app_init import app
from .verification import verification
from .get_username import get_username
from ...databases import ChannelsDB, Channel

async def get_channel_with_verif(channel_id: str, api_key: str) -> Channel:
    verification_type = await verification(api_key)
    channels_db: ChannelsDB = app.state.channels_db
    
    if verification_type == "admin":
        channel = await channels_db.get_channel(channel_id)
    else:
        username = await get_username(api_key)
        channel = await channels_db.get_channel(channel_id, username)
        
    return channel

async def get_channels_with_verif(api_key: str) -> list[Channel]:
    verification_type = await verification(api_key)
    channels_db: ChannelsDB = app.state.channels_db
    
    if verification_type == "admin":
        channels = await channels_db.get_channels()
    else:
        username = await get_username(api_key)
        channels = await channels_db.get_channels(username)
        
    return channels