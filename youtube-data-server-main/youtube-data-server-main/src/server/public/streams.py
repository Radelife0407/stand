from fastapi import Query

from ..app_init import app
from ..utils import build_response, verification

@app.get("/streams/get")
async def streams_get(stream_id: str = Query(...), api_key: str = Query(...)):
    await verification(api_key)

    
    return build_response(success=True, data={"viewers": "streams"})