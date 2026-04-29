# app/models/booking_service.py
from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class BookingService(Base):
    __tablename__ = "booking_services"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)
    quantity = Column(Integer, default=1)
    service_date = Column(Date)
    price_at_booking = Column(Float)

    booking = relationship("Booking", backref="services_booked")
    service = relationship("Service")