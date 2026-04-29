# app/crud/room.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import date
from typing import List, Optional

from app.models import Room, Booking

async def get_all_rooms(db: AsyncSession) -> List[Room]:
    result = await db.execute(select(Room).where(Room.is_active == True).order_by(Room.room_number))
    return result.scalars().all()


async def get_room_by_number(db: AsyncSession, room_number: str) -> Optional[Room]:
    result = await db.execute(select(Room).where(Room.room_number == room_number))
    return result.scalar_one_or_none()


async def get_room_by_id(db: AsyncSession, room_id: int) -> Optional[Room]:
    result = await db.execute(select(Room).where(Room.id == room_id))
    return result.scalar_one_or_none()


async def get_available_rooms(
    db: AsyncSession,
    check_in: date,
    check_out: date,
    room_type: Optional[str] = None,
) -> List[Room]:
    """
    Return active rooms that have no confirmed/checked_in booking overlapping
    the given date range. Cancelled and checked_out bookings are ignored.
    """
    # Subquery: rooms that are blocked (confirmed or checked_in)
    blocked_subq = (
        select(Booking.room_id)
        .where(
            Booking.status.in_(["confirmed", "checked_in"]),
            Booking.check_in < check_out,
            Booking.check_out > check_in,
        )
    )

    stmt = select(Room).where(
        Room.is_active == True,
        Room.id.not_in(blocked_subq),
    )

    if room_type:
        stmt = stmt.where(Room.type == room_type)

    stmt = stmt.order_by(Room.base_price)
    result = await db.execute(stmt)
    return result.scalars().all()