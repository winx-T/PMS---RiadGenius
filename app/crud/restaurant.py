# app/crud/restaurant.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from datetime import date, time
from typing import List, Optional
import uuid

from app.models.restaurant_table import RestaurantTable
from app.models.restaurant_booking import RestaurantBooking


def _new_ref() -> str:
    """Generate an 8-character uppercase booking reference."""
    return uuid.uuid4().hex[:8].upper()


async def _total_seats(db: AsyncSession) -> int:
    result = await db.execute(
        select(func.sum(RestaurantTable.seats)).where(RestaurantTable.is_active == True)
    )
    return result.scalar_one() or 0


async def _already_booked_table_ids(db: AsyncSession, booking_date: date) -> set[int]:
    result = await db.execute(
        select(RestaurantBooking.table_ids).where(RestaurantBooking.booking_date == booking_date)
    )
    booked_ids = set()
    for row in result.scalars().all():
        if row:
            booked_ids.update(row)
    return booked_ids


async def allocate_tables(
    db: AsyncSession,
    guests: int,
    booking_date: date,
) -> list[int]:
    """
    Find a combination of available tables whose total seats >= guests.
    Returns list of table IDs, or empty list if impossible.
    Greedy algorithm: picks smallest available tables first to leave larger tables for bigger groups.
    """
    booked_ids = await _already_booked_table_ids(db, booking_date)

    # Get all active tables not already booked, sorted by seats ascending
    stmt = (
        select(RestaurantTable)
        .where(RestaurantTable.is_active == True, RestaurantTable.id.not_in(booked_ids))
        .order_by(RestaurantTable.seats)
    )
    result = await db.execute(stmt)
    free_tables = result.scalars().all()

    selected, capacity = [], 0
    for table in free_tables:
        if capacity >= guests:
            break
        selected.append(table.id)
        capacity += table.seats

    return selected if capacity >= guests else []


async def create_restaurant_booking(
    db: AsyncSession,
    guest_id: Optional[int],
    booking_date: date,
    time_slot: Optional[time],
    guests: int,
    table_ids: List[int],
    notes: Optional[str] = None,
) -> RestaurantBooking:
    """Create a restaurant booking with pre-allocated table_ids."""
    booking = RestaurantBooking(
        booking_ref=_new_ref(),          # generate a reference
        guest_id=guest_id,
        booking_date=booking_date,
        time=time_slot,
        guests=guests,
        table_ids=table_ids,
        notes=notes or "",
    )
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    return booking


async def get_restaurant_bookings_by_date(
    db: AsyncSession,
    target_date: date,
) -> List[RestaurantBooking]:
    result = await db.execute(
        select(RestaurantBooking)
        .where(RestaurantBooking.booking_date == target_date)
        .options(selectinload(RestaurantBooking.guest))   # eager load guest
    )
    return result.scalars().all()


async def get_restaurant_status(
    db: AsyncSession,
    target_date: date,
) -> dict:
    """
    Return a summary of restaurant occupancy for a given date.
    """
    total_guests_stmt = select(func.sum(RestaurantBooking.guests)).where(
        RestaurantBooking.booking_date == target_date
    )
    total_guests = (await db.execute(total_guests_stmt)).scalar_one() or 0

    max_capacity = await _total_seats(db)

    booked_table_ids = await _already_booked_table_ids(db, target_date)
    reserved_tables_count = len(booked_table_ids)

    total_tables_stmt = select(func.count()).where(RestaurantTable.is_active == True)
    total_tables = (await db.execute(total_tables_stmt)).scalar_one()

    return {
        "date": target_date.isoformat(),
        "total_guests": total_guests,
        "total_tables_reserved": reserved_tables_count,
        "remaining_capacity": max(0, max_capacity - total_guests),
        "max_capacity": max_capacity,
        "tables_total": total_tables,
    }