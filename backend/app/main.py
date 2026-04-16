"""SuiviBF - FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routes import all_routers


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (dev only)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description="Systeme de suivi post-consultation medical - Burkina Faso",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routers
for router in all_routers:
    app.include_router(router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "app": settings.app_name}
