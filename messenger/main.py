from typing import Annotated, Optional
from fastapi import Depends, FastAPI, Form, HTTPException
from pydantic import BaseModel, Field
import asyncio
from sqlalchemy import select
import uvicorn

from databases.database_profiles import UsersDB
from databases.database import init_db

app = FastAPI()








async def main():
    engine = await init_db()
    app.state.database_profile = UsersDB(engine)
    
    

if __name__ == '__main__':
    asyncio.run(main())
    uvicorn.run(app)