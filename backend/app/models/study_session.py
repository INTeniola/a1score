from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    duration = Column(Float, nullable=False)  # Duration in minutes
    topics_covered = Column(JSON, default=list)  # List of topics covered in the session
    session_date = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    notes = Column(String(1000))  # Optional notes about the study session
    efficiency_score = Column(Float)  # Optional efficiency rating (1-10)
    
    # Relationships
    user = relationship("User", back_populates="study_sessions")
