# app/schemas/service.py
from pydantic import BaseModel, field_validator
from datetime import date
from typing import Optional


class ServiceBookingRequest(BaseModel):
    booking_ref: str
    service_name: str          # airport_transfer, guided_tour, dinner
    quantity: int = 1
    service_date: Optional[date] = None

    @field_validator("quantity")
    @classmethod
    def quantity_positive(cls, v):
        if v <= 0:
            raise ValueError("quantity must be positive")
        return v


class ServiceBookingResponse(BaseModel):
    success: bool
    booking_ref: str
    service_name: Optional[str] = None
    quantity: Optional[int] = None
    total_price: Optional[float] = None
    error: Optional[str] = None