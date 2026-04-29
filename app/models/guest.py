# app/models/guest.py
from sqlalchemy import Column, Integer, String, Text, Date
from sqlalchemy.sql import func
from app.database import Base

class Guest(Base):
    __tablename__ = "guests"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(Text, nullable=False)
    passport = Column(String(50))
    cin = Column(String(50))
    nationality = Column(String(100), nullable=False)
    date_of_birth = Column(Date)
    email = Column(String(120))
    phone = Column(String(30))
    created_at = Column(Date, server_default=func.now())