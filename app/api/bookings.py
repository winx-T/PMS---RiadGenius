# app/api/bookings.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from app.database import get_db
from app.crud.booking import (
    create_booking,
    get_booking_by_ref,
    update_booking,
    cancel_booking,
    checkin_booking,
    checkout_booking,
    list_today_arrivals,
    list_today_departures,
    get_bookings_by_date_range,
)
from app.crud.room import get_available_rooms, get_room_by_id
from app.crud.guest import get_guest_by_id
from app.schemas.booking import (
    CreateBookingRequest,
    CreateBookingResponse,
    ModifyBookingRequest,
    ModifyBookingResponse,
    CancelBookingResponse,
    CheckInOutResponse,
    BookingDetailResponse,
)

router = APIRouter(prefix="/reservations", tags=["Reservations"])


@router.post("", response_model=CreateBookingResponse, status_code=status.HTTP_201_CREATED)
async def create_reservation(
    req: CreateBookingRequest,
    db: AsyncSession = Depends(get_db),
):
    """Create a new room reservation."""
    # Verify guest exists
    guest = await get_guest_by_id(db, req.guest_id)
    if not guest:
        return CreateBookingResponse(success=False, error="Guest not found")

    # Check availability for the requested room and dates
    rooms = await get_available_rooms(db, req.check_in, req.check_out)
    available_ids = {r.id for r in rooms}
    if req.room_id not in available_ids:
        return CreateBookingResponse(success=False, error="Room not available for these dates")

    room = await get_room_by_id(db, req.room_id)
    if not room:
        return CreateBookingResponse(success=False, error="Room not found")

    booking = await create_booking(db, {
        "guest_id": req.guest_id,
        "room_id": req.room_id,
        "check_in": req.check_in,
        "check_out": req.check_out,
        "adults": req.adults,
        "children": req.children,
        "extra_bed": req.extra_bed,
        "source": req.source,
        "notes": req.notes,
    })

    return CreateBookingResponse(
        success=True,
        booking_ref=booking.booking_ref,
        room_id=room.room_number,
    )


@router.get("/{ref}", response_model=BookingDetailResponse)
async def get_reservation_detail(
    ref: str,
    db: AsyncSession = Depends(get_db),
):
    """Get details of a specific reservation."""
    booking = await get_booking_by_ref(db, ref)
    if not booking:
        raise HTTPException(status_code=404, detail="Reservation not found")

    room = await get_room_by_id(db, booking.room_id)
    guest = await get_guest_by_id(db, booking.guest_id)

    services_list = []
    if booking.services_booked:
        for bs in booking.services_booked:
            services_list.append({
                "service_name": bs.service.name if bs.service else "unknown",
                "quantity": bs.quantity,
                "service_date": bs.service_date.isoformat() if bs.service_date else None,
                "price": bs.price_at_booking,
            })

    return BookingDetailResponse(
        booking_ref=booking.booking_ref,
        guest_name=guest.full_name if guest else None,
        room_number=room.room_number if room else str(booking.room_id),
        check_in=booking.check_in.isoformat(),
        check_out=booking.check_out.isoformat(),
        adults=booking.adults,
        children=booking.children,
        extra_bed=booking.extra_bed,
        total_price=booking.total_price,
        status=booking.status,
        source=booking.source,
        notes=booking.notes,
        services=services_list,
    )


@router.patch("/{ref}", response_model=ModifyBookingResponse)
async def modify_reservation(
    ref: str,
    req: ModifyBookingRequest,
    db: AsyncSession = Depends(get_db),
):
    """Modify an existing reservation (dates, room type, extra bed, notes)."""
    booking = await get_booking_by_ref(db, ref)
    if not booking:
        raise HTTPException(status_code=404, detail="Reservation not found")

    if booking.status in ("cancelled", "checked_out"):
        raise HTTPException(status_code=409, detail=f"Cannot modify a {booking.status} reservation")

    updates = {}
    if req.notes is not None:
        updates["notes"] = req.notes
    if req.extra_bed is not None:
        updates["extra_bed"] = req.extra_bed

    new_check_in = req.new_check_in or booking.check_in
    new_check_out = req.new_check_out or booking.check_out

    if new_check_out <= new_check_in:
        return ModifyBookingResponse(success=False, booking_ref=ref, error="check_out must be after check_in")

    # If dates or room type changed, re-verify availability
    if req.new_check_in or req.new_check_out or req.new_room_type:
        target_type = req.new_room_type
        if not target_type:
            room_obj = await get_room_by_id(db, booking.room_id)
            target_type = room_obj.type if room_obj else None

        # Check availability excluding current booking's room
        rooms = await get_available_rooms(db, new_check_in, new_check_out, target_type)
        available = [r for r in rooms if r.id != booking.room_id]  # also allow the same room
        if not any(r.id == booking.room_id for r in rooms) and not available:
            return ModifyBookingResponse(
                success=False,
                booking_ref=ref,
                error="No available room for these dates/type"
            )

        # Assign new room: prefer same room if still available, else pick first
        if any(r.id == booking.room_id for r in rooms):
            new_room_id = booking.room_id
        else:
            new_room_id = available[0].id if available else None
            if new_room_id is None:
                return ModifyBookingResponse(success=False, booking_ref=ref, error="No available room")

        updates["room_id"] = new_room_id
        updates["check_in"] = new_check_in
        updates["check_out"] = new_check_out

    if updates:
        await update_booking(db, ref, updates)

    return ModifyBookingResponse(success=True, booking_ref=ref)


@router.delete("/{ref}", response_model=CancelBookingResponse)
async def cancel_reservation(
    ref: str,
    db: AsyncSession = Depends(get_db),
):
    """Cancel a reservation."""
    booking = await cancel_booking(db, ref)
    if not booking:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return CancelBookingResponse(success=True, booking_ref=ref)


@router.post("/{ref}/checkin", response_model=CheckInOutResponse)
async def checkin_reservation(
    ref: str,
    db: AsyncSession = Depends(get_db),
):
    """Mark a reservation as checked in."""
    booking = await checkin_booking(db, ref)
    if not booking:
        raise HTTPException(status_code=409, detail="Cannot check in (status must be 'confirmed')")
    return CheckInOutResponse(success=True, message=f"Check-in successful for {ref}")


@router.post("/{ref}/checkout", response_model=CheckInOutResponse)
async def checkout_reservation(
    ref: str,
    db: AsyncSession = Depends(get_db),
):
    """Mark a reservation as checked out."""
    booking = await checkout_booking(db, ref)
    if not booking:
        raise HTTPException(status_code=409, detail="Cannot check out (status must be 'checked_in')")
    return CheckInOutResponse(success=True, message=f"Check-out successful for {ref}")