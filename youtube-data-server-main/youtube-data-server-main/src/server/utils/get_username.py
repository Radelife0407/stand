from ..app_init import app

async def get_username(api_key: str) -> str:
    users_db = app.state.users_db
    return await users_db.get_username(api_key)