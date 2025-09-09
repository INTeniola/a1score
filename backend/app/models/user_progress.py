from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    topic = Column(String(255), nullable=False, index=True)
    completion_percentage = Column(Float, nullable=False, default=0.0)  # 0.0 to 100.0
    last_studied = Column(DateTime(timezone=True), server_default=func.now())
    study_time = Column(Float, default=0.0)  # Total study time in minutes for this topic
    difficulty_level = Column(String(50))  # Current difficulty level for this topic
    mastery_score = Column(Float, default=0.0)  # Mastery score (0.0 to 10.0)
    notes = Column(String(1000))  # User notes about progress
    metadata = Column(JSON, default=dict)  # Additional progress metadata
    
    # Relationships
    user = relationship("User", back_populates="user_progress")
    
    # Composite index for efficient queries
    __table_args__ = (
        {"extend_existing": True}
    )
