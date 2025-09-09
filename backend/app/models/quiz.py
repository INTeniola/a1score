from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, Enum, DateTime, Boolean, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class DifficultyLevel(enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class QuizGenerationStatus(enum.Enum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"

class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    questions = Column(JSON, nullable=False)  # Store questions as JSON array
    difficulty_level = Column(Enum(DifficultyLevel), nullable=False, default=DifficultyLevel.INTERMEDIATE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    time_limit = Column(Integer)  # Time limit in minutes (optional)
    passing_score = Column(Integer, default=70)  # Passing score percentage
    
    # AI Generation fields
    is_ai_generated = Column(Boolean, default=False)
    generation_status = Column(Enum(QuizGenerationStatus), default=QuizGenerationStatus.PENDING)
    generation_model = Column(String(100))  # Model used for generation (e.g., "gpt-3.5-turbo", "huggingface")
    generation_prompt = Column(Text)  # Prompt used for generation
    generation_metadata = Column(JSON)  # Additional generation metadata
    quality_score = Column(Float)  # AI-assessed quality score (0-1)
    generation_time = Column(Float)  # Time taken to generate in seconds
    
    # Relationships
    document = relationship("Document", back_populates="quizzes")
    quiz_attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")
