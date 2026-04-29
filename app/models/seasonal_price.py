# app/models/seasonal_price.py
from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from app.database import Base


class SeasonalPrice(Base):
    __tablename__ = "seasonal_prices"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    price = Column(Float, nullable=False)