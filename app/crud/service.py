# app/crud/service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.models.service import Service


async def get_all_services(db: AsyncSession) -> List[Service]:
    result = await db.execute(select(Service).where(Service.is_active == True))
    return result.scalars().all()


async def get_service_by_id(db: AsyncSession, service_id: int) -> Optional[Service]:
    result = await db.execute(select(Service).where(Service.id == service_id))
    return result.scalar_one_or_none()


async def get_service_by_name(db: AsyncSession, name: str) -> Optional[Service]:
    result = await db.execute(select(Service).where(Service.name == name))
    return result.scalar_one_or_none()