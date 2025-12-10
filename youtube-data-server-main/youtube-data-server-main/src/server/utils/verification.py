from fastapi import HTTPException
from dotenv import load_dotenv
import os

from ..app_init import app

load_dotenv()

def admin_verification(api_key: str) -> None:
    if check_admin_api_key(api_key):
        return
    raise HTTPException(status_code=403, detail="Invalid API key")

def check_admin_api_key(api_key: str) -> bool:
    if api_key == os.getenv('ADMIN_API_KEY'):
        return True
    return False

async def public_verification(api_key: str) -> str:
    if await check_public_api_key(api_key):
        return
    raise HTTPException(status_code=403, detail="Invalid API key")

async def check_public_api_key(api_key: str) -> bool:
    api_keys: list[str] = await app.state.users_db.get_api_keys()
    if api_key in api_keys:
        return True
    return False

async def verification(api_key: str) -> str:
    if check_admin_api_key(api_key):
        return "admin"
    if await check_public_api_key(api_key):
        return "user"
    raise HTTPException(status_code=403, detail="Invalid API key")

