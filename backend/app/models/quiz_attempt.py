from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    answers = Column(JSON, nullable=False)  # User's answers as JSON
    score = Column(Float, nullable=False)  # Score percentage
    time_taken = Column(Float)  # Time taken in minutes
    completed_at = Column(DateTime(timezone=True), server_default=func.now())
    is_passed = Column(Boolean, default=False)
    
    # Relationships
    quiz = relationship("Quiz", back_populates="quiz_attempts")
    user = relationship("User")
