from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text
from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=False, default="General", index=True)
    priority = Column(String(50), nullable=False, default="medium", index=True)  # low, medium, high, critical
    status = Column(String(50), nullable=False, default="pending", index=True)    # pending, in_progress, completed
    due_date = Column(String(50), nullable=True)  # ISO YYYY-MM-DD
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
