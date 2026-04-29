# app/api/rooms.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from app.database import get_db
from app.crud.room import get_available_rooms
from app.schemas.room import RoomAvailabilityResponse

router = APIRouter(prefix="/rooms", tags=["Rooms"])


@router.get("/availability", response_model=RoomAvailabilityResponse)
async def rooms_availability(
    check_in: date = Query(..., description="Arrival date (YYYY-MM-DD)"),
    check_out: date = Query(..., description="Departure date (YYYY-MM-DD)"),
    room_type: str = Query("", description="Room type: standard, deluxe, suite, single"),
    db: AsyncSession = Depends(get_db),
):
    """Check room availability for given dates."""
    rooms = await get_available_rooms(db, check_in, check_out, room_type or None)
    return RoomAvailabilityResponse(
        available=bool(rooms),
        rooms=[
            {
                "room_id": r.room_number,
                "type": r.type,
                "capacity": r.capacity,
                "base_price": r.base_price,
                "description": r.description,
            }
            for r in rooms
        ],
        check_in=check_in.isoformat(),
        check_out=check_out.isoformat(),
    )