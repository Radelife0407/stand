from fastapi import Query

from ..app_init import app
from ..utils import build_response, generate_api_key, admin_verification

@app.get("/admin/users/get/all")
async def admin_users_get_all(api_key: str = Query(...)):
    admin_verification(api_key)
    
    users_db = app.state.users_db
    users = await users_db.get_all()
    
    return build_response(success=True, data=users)

@app.post("/admin/users/create")
async def admin_users_create(username: str = Query(...), api_key: str = Query(...)):    
    admin_verification(api_key)

    user_api_key = generate_api_key(username)
    
    users_db = app.state.users_db
    await users_db.update(username, user_api_key)
    
    return build_response(success=True)

@app.delete("/admin/users/delete")
async def admin_users_delete(username: str = Query(...), api_key: str = Query(...)):
    admin_verification(api_key)
    
    users_db = app.state.users_db
    await users_db.delete(username)
    
    return build_response(success=True)