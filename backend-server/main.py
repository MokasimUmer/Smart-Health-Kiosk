"""
Smart Health Kiosk — **Receipt Upload** component (API slice).

Run:  uvicorn main:app --reload
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.infrastructure.database.session import init_db
from src.presentation.api_v1.subscriptions import router as upload_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Smart Health Kiosk — Receipt Upload",
    version="0.1.0-upload",
    description="Single component: multipart receipt upload with Clean Architecture.",
    lifespan=lifespan,
)

app.include_router(upload_router)

try:
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
except RuntimeError:
    pass
