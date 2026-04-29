# app/models/booking.py
from sqlalchemy import Column, Integer, String, Float, Boolean, Date, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = {'extend_existing': True}
    id = Column(Integer, primary_key=True, index=True)
    booking_ref = Column(String(20), unique=True, nullable=False, index=True)
    guest_id = Column(Integer, ForeignKey("guests.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    check_in = Column(Date, nullable=False, index=True)
    check_out = Column(Date, nullable=False)
    adults = Column(Integer, nullable=False)
    children = Column(Integer, default=0)
    extra_bed = Column(Boolean, default=False)
    total_price = Column(Float)
    status = Column(String(20), nullable=False, default="confirmed")  # confirmed, checked_in, checked_out, cancelled
    source = Column(String(50), nullable=False)  # booking.com, whatsapp, walk-in, direct, repeat
    notes = Column(Text)
    created_at = Column(Date, server_default=func.now())
    updated_at = Column(Date, server_default=func.now(), onupdate=func.now())

    guest = relationship("Guest")
    room = relationship("Room")