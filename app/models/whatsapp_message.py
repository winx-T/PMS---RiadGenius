# app/models/whatsapp_message.py
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class WhatsAppMessage(Base):
    __tablename__ = "whatsapp_messages"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(Integer, ForeignKey("whatsapp_threads.id", ondelete="CASCADE"), nullable=False)
    direction = Column(String(5), nullable=False)  # 'in' or 'out'
    content = Column(Text)
    sent_at = Column(DateTime, server_default=func.now())
    is_read = Column(Boolean, default=False)