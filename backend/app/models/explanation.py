from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, Enum, DateTime, Float, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class ExplanationType(enum.Enum):
    FEYNMAN = "feynman"
    ANALOGY = "analogy"
    STEP_BY_STEP = "step_by_step"
    VISUAL = "visual"
    COMPARISON = "comparison"

class ComplexityLevel(enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

class ExplanationStatus(enum.Enum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"

class ContentExplanation(Base):
    __tablename__ = "content_explanations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=True, index=True)
    source_content = Column(Text, nullable=False)  # Original content to explain
    explanation_type = Column(Enum(ExplanationType), nullable=False)
    complexity_level = Column(Enum(ComplexityLevel), nullable=False)
    
    # Generated explanation content
    simplified_explanation = Column(Text, nullable=False)
    key_concepts = Column(JSON)  # List of key concepts identified
    analogies = Column(JSON)  # Generated analogies and examples
    step_by_step_breakdown = Column(JSON)  # Step-by-step learning path
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    status = Column(Enum(ExplanationStatus), default=ExplanationStatus.PENDING)
    generation_model = Column(String(100))  # AI model used for generation
    generation_time = Column(Float)  # Time taken to generate in seconds
    
    # Quality metrics
    readability_score = Column(Float)  # Flesch reading ease score
    complexity_reduction = Column(Float)  # How much complexity was reduced
    user_rating = Column(Float)  # User rating of explanation quality (1-5)
    usage_count = Column(Integer, default=0)  # How many times this explanation was accessed
    
    # Relationships
    user = relationship("User", back_populates="explanations")
    document = relationship("Document", back_populates="explanations")
    learning_paths = relationship("LearningPath", back_populates="explanation", cascade="all, delete-orphan")

class LearningPath(Base):
    __tablename__ = "learning_paths"

    id = Column(Integer, primary_key=True, index=True)
    explanation_id = Column(Integer, ForeignKey("content_explanations.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Path structure
    path_name = Column(String(255), nullable=False)
    path_description = Column(Text)
    steps = Column(JSON, nullable=False)  # Array of learning steps
    prerequisites = Column(JSON)  # Required prior knowledge
    learning_objectives = Column(JSON)  # What user will learn
    
    # Progress tracking
    current_step = Column(Integer, default=0)
    completed_steps = Column(JSON, default=list)  # List of completed step indices
    progress_percentage = Column(Float, default=0.0)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    estimated_duration = Column(Integer)  # Estimated time in minutes
    
    # Relationships
    explanation = relationship("ContentExplanation", back_populates="learning_paths")
    user = relationship("User", back_populates="learning_paths")

class ExplanationFeedback(Base):
    __tablename__ = "explanation_feedback"

    id = Column(Integer, primary_key=True, index=True)
    explanation_id = Column(Integer, ForeignKey("content_explanations.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Feedback content
    rating = Column(Integer, nullable=False)  # 1-5 rating
    helpfulness_score = Column(Integer)  # 1-5 how helpful was the explanation
    clarity_score = Column(Integer)  # 1-5 how clear was the explanation
    feedback_text = Column(Text)  # Optional text feedback
    
    # Specific feedback
    was_too_simple = Column(Boolean, default=False)
    was_too_complex = Column(Boolean, default=False)
    needed_more_examples = Column(Boolean, default=False)
    needed_more_analogies = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    explanation = relationship("ContentExplanation")
    user = relationship("User")
