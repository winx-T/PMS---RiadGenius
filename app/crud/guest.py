# app/crud/guest.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import Optional, List


from app.models import Guest

async def create_guest(db: AsyncSession, data: dict) -> Guest:
    """Create a new guest."""
    guest = Guest(**data)
    db.add(guest)
    await db.commit()
    await db.refresh(guest)
    return guest


async def get_guest_by_id(db: AsyncSession, guest_id: int) -> Optional[Guest]:
    result = await db.execute(select(Guest).where(Guest.id == guest_id))
    return result.scalar_one_or_none()


async def get_guest_by_phone(db: AsyncSession, phone: str) -> Optional[Guest]:
    result = await db.execute(select(Guest).where(Guest.phone == phone))
    return result.scalar_one_or_none()


async def get_guest_by_email(db: AsyncSession, email: str) -> Optional[Guest]:
    result = await db.execute(select(Guest).where(Guest.email == email))
    return result.scalar_one_or_none()


async def search_guests(db: AsyncSession, query: str, limit: int = 20) -> List[Guest]:
    """Search by full_name, phone, or email (case-insensitive partial match)."""
    pattern = f"%{query}%"
    stmt = (
        select(Guest)
        .where(
            or_(
                Guest.full_name.ilike(pattern),
                Guest.phone.ilike(pattern),
                Guest.email.ilike(pattern),
            )
        )
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def list_guests(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Guest]:
    result = await db.execute(
        select(Guest).offset(skip).limit(limit).order_by(Guest.full_name)
    )
    return result.scalars().all()