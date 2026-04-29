# app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from app.config import settings

# Import all API routers
from app.api import rooms, bookings, services, restaurant, whatsapp, staff


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables automatically in debug mode (development only)
    if settings.DEBUG:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="RiadGenius PMS",
    description="Lightweight AI-assisted Property Management System for RiadGenius",
    version="1.0.0",
    lifespan=lifespan,
)

# Include REST API routers
app.include_router(rooms.router)
app.include_router(bookings.router)
app.include_router(services.router)
app.include_router(restaurant.router)
app.include_router(whatsapp.router)

# Include Reception Dashboard (staff interface)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(staff.router)


@app.get("/health", tags=["meta"])
async def health():
    return {"status": "ok"}