# app/schemas/restaurant.py
from pydantic import BaseModel, field_validator
from datetime import date, time as dt_time
from typing import Optional, List


class RestaurantBookingRequest(BaseModel):
    guest_id: Optional[int] = None
    booking_date: date
    time: Optional[dt_time] = None
    guests: int
    notes: Optional[str] = None

    @field_validator("guests")
    @classmethod
    def guests_positive(cls, v):
        if v <= 0:
            raise ValueError("guests must be positive")
        return v


class RestaurantBookingResponse(BaseModel):
    success: bool
    booking_ref: Optional[str] = None
    guests: Optional[int] = None
    table_ids: Optional[List[int]] = None
    error: Optional[str] = None


class RestaurantStatusResponse(BaseModel):
    date: str
    total_guests: int
    total_tables_reserved: int
    remaining_capacity: int
    max_capacity: int
    tables_total: int