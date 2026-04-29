# app/models/room.py
from sqlalchemy import Column, Integer, String, Float, Boolean
from app.database import Base

class Room(Base):
    __tablename__ = "rooms"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(10), unique=True, nullable=False, index=True)
    type = Column(String(20), nullable=False)
    capacity = Column(Integer, nullable=False)
    base_price = Column(Float, nullable=False)
    high_season_price = Column(Float)
    peak_price = Column(Float)
    extra_bed_price = Column(Float, default=200.0)
    description = Column(String(255))
    is_active = Column(Boolean, default=True)