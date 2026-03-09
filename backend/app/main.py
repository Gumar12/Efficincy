from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import projects, notes, sessions
import os


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create data/ directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    # Create tables (in production use Alembic migrations)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="DayPilot API", lifespan=lifespan)

# CORS — fallback for dev, primary path is through Next.js rewrites
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router)
app.include_router(notes.router)
app.include_router(sessions.router)
