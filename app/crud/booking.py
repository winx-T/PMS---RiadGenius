# app/crud/booking.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload
from datetime import date
from typing import Optional, List
import uuid

from app.models import Booking, Room


def _generate_ref() -> str:
    """Generate an 8-char uppercase booking reference."""
    return uuid.uuid4().hex[:8].upper()


async def create_booking(db: AsyncSession, data: dict) -> Booking:
    """Create a new booking after checking availability (caller must verify)."""
    booking = Booking(
        booking_ref=_generate_ref(),
        **data
    )
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    return booking


async def get_booking_by_ref(db: AsyncSession, ref: str) -> Optional[Booking]:
    result = await db.execute(select(Booking).where(Booking.booking_ref == ref.upper()))
    return result.scalar_one_or_none()


async def get_bookings_by_date_range(
    db: AsyncSession,
    start: date,
    end: date,
    status: Optional[str] = None,
) -> List[Booking]:
    """Get bookings that overlap [start, end]."""
    stmt = select(Booking).where(
        Booking.check_in < end,
        Booking.check_out > start,
    )
    if status:
        stmt = stmt.where(Booking.status == status)
    stmt = stmt.order_by(Booking.check_in)
    result = await db.execute(stmt)
    return result.scalars().all()


async def update_booking(
    db: AsyncSession,
    ref: str,
    updates: dict,
) -> Optional[Booking]:
    """Update booking fields. Returns updated booking or None if not found."""
    booking = await get_booking_by_ref(db, ref)
    if not booking:
        return None

    for key, value in updates.items():
        if hasattr(booking, key):
            setattr(booking, key, value)

    await db.commit()
    await db.refresh(booking)
    return booking


async def cancel_booking(db: AsyncSession, ref: str) -> Optional[Booking]:
    """Set booking status to 'cancelled'."""
    return await update_booking(db, ref, {"status": "cancelled"})


async def checkin_booking(db: AsyncSession, ref: str) -> Optional[Booking]:
    """Set booking status to 'checked_in' (only allowed from 'confirmed')."""
    booking = await get_booking_by_ref(db, ref)
    if not booking or booking.status != "confirmed":
        return None
    return await update_booking(db, ref, {"status": "checked_in"})


async def checkout_booking(db: AsyncSession, ref: str) -> Optional[Booking]:
    """Set booking status to 'checked_out' (only allowed from 'checked_in')."""
    booking = await get_booking_by_ref(db, ref)
    if not booking or booking.status != "checked_in":
        return None
    return await update_booking(db, ref, {"status": "checked_out"})


async def list_today_arrivals(db: AsyncSession, target_date: date) -> List[Booking]:
    """Bookings where check_in == target_date and status is confirmed."""
    result = await db.execute(
        select(Booking)
        .where(
            Booking.check_in == target_date,
            Booking.status == "confirmed",
        )
        .options(selectinload(Booking.guest), selectinload(Booking.room))
    )
    return result.scalars().all()


async def list_today_departures(db: AsyncSession, target_date: date) -> List[Booking]:
    """Bookings where check_out == target_date and status is checked_in."""
    result = await db.execute(
        select(Booking)
        .where(
            Booking.check_out == target_date,
            Booking.status == "checked_in",
        )
        .options(selectinload(Booking.guest), selectinload(Booking.room))
    )
    return result.scalars().all()