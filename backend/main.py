"""
FastAPI application entry point.
In Express terms: this is your app.js / index.ts where you set up middleware and routes.

Run locally:  uvicorn main:app --reload
In Docker:    handled by docker-compose
"""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database import engine
from models import Base
from routes import chat, deployments

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")
log = logging.getLogger("main")

# Push .env values into os.environ so ADK/google-genai can find them
if settings.google_api_key:
    os.environ["GOOGLE_API_KEY"] = settings.google_api_key
    key = settings.google_api_key
    log.info("GOOGLE_API_KEY loaded from .env: '%s...%s' (%d chars)", key[:4], key[-4:], len(key))
else:
    log.warning("GOOGLE_API_KEY is EMPTY — agent will use fallback decision tree (no LLM)")
    log.warning("Set it in backend/.env — get a key at https://aistudio.google.com/apikey")

if settings.google_model:
    os.environ["GOOGLE_MODEL"] = settings.google_model
    log.info("GOOGLE_MODEL loaded from .env: '%s'", settings.google_model)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs on startup/shutdown (like Express app.listen callback).
    Creates database tables if they don't exist.
    """
    # Startup: create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created/verified.")

    yield  # App runs here

    # Shutdown: close DB connections
    await engine.dispose()


# Create the FastAPI app (like const app = express())
app = FastAPI(
    title="AI Deployment Agent",
    description="Natural language powered app deployment",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware — allows frontend (localhost:5173) to call backend (localhost:8000)
# In Express: app.use(cors({ origin: [...] }))
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route modules (like app.use("/api", chatRouter) in Express)
app.include_router(chat.router)
app.include_router(deployments.router)


@app.get("/api/health")
async def health():
    """Health check endpoint — useful for Docker health checks."""
    return {"status": "ok"}
