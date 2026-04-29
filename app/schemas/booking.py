# app/schemas/booking.py
from pydantic import BaseModel, field_validator
from datetime import date
from typing import Optional


class CreateBookingRequest(BaseModel):
    guest_id: int
    room_id: int
    check_in: date
    check_out: date
    adults: int
    children: int = 0
    extra_bed: bool = False
    source: str = "direct"   # booking.com, whatsapp, walk-in, direct, repeat
    notes: Optional[str] = None

    @field_validator("check_out")
    @classmethod
    def check_out_after_check_in(cls, v, info):
        if "check_in" in info.data and v <= info.data["check_in"]:
            raise ValueError("check_out must be after check_in")
        return v


class CreateBookingResponse(BaseModel):
    success: bool
    booking_ref: Optional[str] = None
    room_id: Optional[str] = None
    error: Optional[str] = None


class ModifyBookingRequest(BaseModel):
    new_check_in: Optional[date] = None
    new_check_out: Optional[date] = None
    new_room_type: Optional[str] = None   # if changing room type, we'll reassign
    extra_bed: Optional[bool] = None
    notes: Optional[str] = None


class ModifyBookingResponse(BaseModel):
    success: bool
    booking_ref: str
    error: Optional[str] = None


class CancelBookingResponse(BaseModel):
    success: bool
    booking_ref: str


class CheckInOutResponse(BaseModel):
    success: bool
    message: str


class BookingDetailResponse(BaseModel):
    booking_ref: str
    guest_name: Optional[str] = None
    room_number: str
    check_in: str
    check_out: str
    adults: int
    children: int
    extra_bed: bool
    total_price: Optional[float] = None
    status: str
    source: str
    notes: Optional[str] = None
    services: list = []