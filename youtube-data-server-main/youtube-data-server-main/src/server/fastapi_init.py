import uvicorn

from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi import Request

from .app_init import app
from .admin import *
from .public import *

async def run_server() -> None:
    config = uvicorn.Config("main:app", host="0.0.0.0", port=8005, reload=False)
    server = uvicorn.Server(config)
    
    await server.serve()