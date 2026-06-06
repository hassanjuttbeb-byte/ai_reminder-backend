from sqlalchemy import Column, Integer, String, Boolean, Date, Time, DateTime, func, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)
    due_date = Column(Date, nullable=True)
    due_time = Column(Time, nullable=True)
    is_completed = Column(Boolean, default=False, nullable=False)
    email = Column(String, nullable=True, index=True)
    
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # Cascade deletes to reminders when task is deleted
    reminders = relationship("Reminder", back_populates="task", cascade="all, delete-orphan")
