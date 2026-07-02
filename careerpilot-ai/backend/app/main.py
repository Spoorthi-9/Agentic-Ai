"""
CareerPilot AI - FastAPI application entrypoint.

Routers are added incrementally as each agent is implemented
(see project README for build order). Currently wired: Auth,
Resume Analysis Agent (Agent 1).
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.core.config import settings
from app.db.session import Base, engine
import app.models  # noqa: F401 - ensures all models are registered on Base
from app.routers import auth, resume

app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-Agent AI Internship & Placement Assistant",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    # For the hackathon/dev setup we auto-create tables against SQLite.
    # In production, use Alembic migrations instead of create_all.
    Base.metadata.create_all(bind=engine)
    logger.info(f"{settings.APP_NAME} started | env={settings.ENV} | llm={settings.LLM_PROVIDER}")


@app.get("/api/health", tags=["Health"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}


app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(resume.router, prefix=settings.API_V1_PREFIX)
