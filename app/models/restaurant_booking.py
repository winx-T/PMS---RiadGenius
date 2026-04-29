# app/models/restaurant_booking.py
from sqlalchemy import Column, Integer, String, Date, Time, Text, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class RestaurantBooking(Base):
    __tablename__ = "restaurant_bookings"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    booking_ref = Column(String(20), unique=True)   # optional external reference
    guest_id = Column(Integer, ForeignKey("guests.id"))
    booking_date = Column(Date, nullable=False, index=True)
    time = Column(Time)
    guests = Column(Integer, nullable=False)
    table_ids = Column(ARRAY(Integer), default=[])
    notes = Column(Text)
    created_at = Column(Date, server_default=func.now())

    guest = relationship("Guest")