# app/models/task.py
from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    assigned_to = Column(Integer, ForeignKey("staff.id"))
    task_type = Column(String(50), nullable=False)
    booking_id = Column(Integer, ForeignKey("bookings.id"))
    due_date = Column(Date, nullable=False)
    completed = Column(Boolean, default=False)
    notes = Column(Text)

    booking = relationship("Booking")          # <--- add this