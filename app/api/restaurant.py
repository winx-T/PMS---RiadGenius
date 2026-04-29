# app/api/restaurant.py
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date, time
from typing import Optional

from app.database import get_db
from app.crud.restaurant import (
    allocate_tables,
    create_restaurant_booking,
    get_restaurant_bookings_by_date,
    get_restaurant_status,
)
from app.crud.guest import get_guest_by_id
from app.schemas.restaurant import (
    RestaurantBookingRequest,
    RestaurantBookingResponse,
    RestaurantStatusResponse,
)

router = APIRouter(prefix="/restaurant", tags=["Restaurant"])


@router.post("/bookings", response_model=RestaurantBookingResponse, status_code=201)
async def book_restaurant(
    req: RestaurantBookingRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Book restaurant tables for a given date and number of guests.
    Automatically allocates tables.
    """
    # Check guest exists if provided
    guest = None
    if req.guest_id:
        guest = await get_guest_by_id(db, req.guest_id)
        if not guest:
            raise HTTPException(status_code=404, detail="Guest not found")

    # Try to allocate tables
    table_ids = await allocate_tables(db, req.guests, req.booking_date)
    if not table_ids:
        return RestaurantBookingResponse(
            success=False,
            error="Not enough available tables for this number of guests on this date",
        )

    # Create the restaurant booking
    booking = await create_restaurant_booking(
        db=db,
        guest_id=req.guest_id,
        booking_date=req.booking_date,
        time_slot=req.time,
        guests=req.guests,
        table_ids=table_ids,
        notes=req.notes,
    )

    return RestaurantBookingResponse(
        success=True,
        booking_ref=booking.booking_ref,
        guests=booking.guests,
        table_ids=table_ids,
    )


@router.get("/status", response_model=RestaurantStatusResponse)
async def restaurant_status(
    date: str = Query(..., description="Date (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db),
):
    """Get restaurant occupancy and remaining capacity for a given date."""
    try:
        target_date = date.fromisoformat(date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")
    status = await get_restaurant_status(db, target_date)
    return RestaurantStatusResponse(**status)