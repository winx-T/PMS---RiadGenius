# app/models/restaurant_table.py
from sqlalchemy import Column, Integer, String, Boolean
from app.database import Base


class RestaurantTable(Base):
    __tablename__ = "restaurant_tables"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    table_number = Column(String(10), unique=True, nullable=False)
    seats = Column(Integer, nullable=False)
    location = Column(String(50))  # terrasse, intérieur
    is_active = Column(Boolean, default=True)