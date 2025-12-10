from typing import Annotated, Optional
from fastapi import Depends, FastAPI, Form, HTTPException
from pydantic import BaseModel, Field
import asyncio
from sqlalchemy import select
import uvicorn

from database import User, UsersDB

app = FastAPI()



users_db = UsersDB()

# class NewData(BaseModel):
#     name: str = Form()
#     surname: str = Form()
#     secondname: str = Form()
#     number: str = Form()

@app.post("/create_data")
async def create_data(name: str = Form(),
    surname: str = Form(),
    secondname: str = Form(),
    number: str = Form()):
      
      await users_db.update(
            name=name,
            surname=surname,
            secondname=secondname,
            number=number
        )
      return {"data": dict()}

@app.delete("/users/{user_id}")
async def delete_user(user_id: int):
    async with users_db.async_session() as session:
        async with session.begin():
            user = await session.get(User, user_id)
            if user is None:
                raise HTTPException(status_code=404, detail="User not found")
            
            await session.delete(user)

        return {"deleted_id": user_id}
      


@app.get("/get_tests")
async def read_data():
      async with users_db.async_session() as session:
        query = select(User)
        result = await session.execute(query)
        users = result.scalars().all()
        
        users_list = []
        for user in users:
            users_list.append({
                "id": user.id,
                "name": user.name,
                "surname": user.surname,
                "secondname":user.secondname,
                "number":user.number
            })
        
        return {
            "users": users_list
        }


async def main():
    await users_db.init_db()
    

if __name__ == '__main__':
    asyncio.run(main())
    uvicorn.run(app)
    

                  



