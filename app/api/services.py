# app/api/services.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from typing import Optional

from app.database import get_db
from app.crud.service import get_service_by_name, get_service_by_id
from app.crud.booking import get_booking_by_ref
from app.models.booking_service import BookingService
from app.schemas.service import ServiceBookingRequest, ServiceBookingResponse

router = APIRouter(prefix="/services", tags=["Services"])


@router.post("/bookings", response_model=ServiceBookingResponse, status_code=status.HTTP_201_CREATED)
async def book_extra_service(
    req: ServiceBookingRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Book a non-restaurant service: airport_transfer, guided_tour, dinner.
    The booking must already exist (by booking_ref).
    """
    # Verify booking exists
    booking = await get_booking_by_ref(db, req.booking_ref)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    # Verify service exists
    service = await get_service_by_name(db, req.service_name)
    if not service:
        raise HTTPException(status_code=404, detail=f"Service '{req.service_name}' not found")

    # Create the booking-service link
    bs = BookingService(
        booking_id=booking.id,
        service_id=service.id,
        quantity=req.quantity,
        service_date=req.service_date,
        price_at_booking=service.price * req.quantity,
    )
    db.add(bs)
    await db.commit()
    await db.refresh(bs)

    return ServiceBookingResponse(
        success=True,
        booking_ref=booking.booking_ref,
        service_name=service.name,
        quantity=req.quantity,
        total_price=bs.price_at_booking,
    )