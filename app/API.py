from contextlib import asynccontextmanager
from typing import Annotated, Optional
import webbrowser
from fastapi import Depends, FastAPI, Form, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
import asyncio
from sqlalchemy import select
import uvicorn

from bases.tasks_db import Task


@asynccontextmanager
async def lifespan(app: FastAPI):
    webbrowser.open('http://127.0.0.1:8005/')
    yield

app = FastAPI(lifespan=lifespan)

async def run_server() -> None:
    config = uvicorn.Config("main:app", host="0.0.0.0", port=8005, reload=False)
    server = uvicorn.Server(config)
    
    await server.serve()

@app.post("/create_task")
async def create_task(
    taskname: str = Form(),
    time: str = Form()):
      
      await app.state.tasks_db.update(
            taskname=taskname,
            time = time
            
        )
      return {"data": dict()}

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int):
    async with app.state.tasks_db.async_session() as session:
        async with session.begin():
            task = await session.get(Task, task_id)
            if task is None:
                raise HTTPException(status_code=404, detail="task not found")
            
            await session.delete(task)

        return {"deleted_id": task_id}
      

@app.get("/get_tasks")
async def read_tasks():
      async with app.state.tasks_db.async_session() as session:
        query = select(Task)
        result = await session.execute(query)
        tasks = result.scalars().all()
        
        tasks_list = []
        for task in tasks:
            tasks_list.append({
                "id": task.id,
                "taskname": task.taskname,
                "time": task.time,
                })
        
        return {
            "tasks": tasks_list
        }
