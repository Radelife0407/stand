import webbrowser
from fastapi import FastAPI
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    webbrowser.open('http://127.0.0.1:8005/')
    yield

app = FastAPI(lifespan=lifespan)