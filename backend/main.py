from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from backend.api import health_router, investigate_router
from backend.core import settings, setup_logging

setup_logging()

app = FastAPI(
    title="AI Kubernetes Agent",
    description="On-demand Kubernetes troubleshooting with AI",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(investigate_router)


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("Starting {}", settings.app_name)


@app.on_event("shutdown")
async def on_shutdown() -> None:
    logger.info("Shutting down {}", settings.app_name)
