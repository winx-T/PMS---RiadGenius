# app/models/service.py
from sqlalchemy import Column, Integer, String, Float, Boolean, Text
from app.database import Base


class Service(Base):
    __tablename__ = "services"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # airport_transfer, guided_tour, dinner
    description = Column(Text)
    price = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)