# app/models/staff.py
from sqlalchemy import Column, Integer, String
from app.database import Base


class Staff(Base):
    __tablename__ = "staff"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    role = Column(String(50), nullable=False)  # manager, receptionist, housekeeping, cook
    phone = Column(String(30))
    pin_code = Column(String(10))
    