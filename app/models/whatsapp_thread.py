# app/models/whatsapp_thread.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class WhatsAppThread(Base):
    __tablename__ = "whatsapp_threads"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(30), unique=True, nullable=False)
    guest_id = Column(Integer, ForeignKey("guests.id"))
    last_message = Column(DateTime)
    archived = Column(Boolean, default=False)

    guest = relationship("Guest")