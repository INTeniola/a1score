from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import os

from app.core.database import get_db
from app.models.user import User
from app.models.quiz import DifficultyLevel, QuizGenerationStatus
from app.utils.dependencies import get_current_active_user
from app.services.quiz_generator import QuizGenerationService

router = APIRouter()

# Pydantic models
class QuizGenerationRequest(BaseModel):
    document_id: Optional[int] = None
    content: Optional[str] = None
    difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    num_questions: int = Field(5, ge=1, le=20)
    topics: Optional[List[str]] = None
    title: Optional[str] = None

class QuizGenerationResponse(BaseModel):
    success: bool
    quiz_id: int
    num_questions: int
    generation_time: float
    quality_score: float

class QuizStatusResponse(BaseModel):
    quiz_id: int
    status: str
    is_ai_generated: bool
    generation_model: Optional[str] = None
    generation_time: Optional[float] = None
    generation_metadata: Optional[Dict[str, Any]] = None
    quality_score: Optional[float] = None
    num_questions: int

class QuizInfo(BaseModel):
    id: int
    title: str
    document_id: Optional[int] = None
    difficulty_level: str
    is_ai_generated: bool
    generation_status: Optional[str] = None
    num_questions: int
    created_at: str
    is_active: bool
    quality_score: Optional[float] = None

class QuizStatistics(BaseModel):
    total_quizzes: int
    ai_generated_quizzes: int
    average_quality_score: float
    difficulty_distribution: Dict[str, int]
    generation_success_rate: float
    model_info: Dict[str, Any]

# Global processing status tracking (in production, use Redis or database)
generation_status: Dict[int, Dict[str, Any]] = {}

def update_generation_status(quiz_id: int, status: str, message: str, result: Optional[Dict] = None):
    """Update generation status for a quiz."""
    generation_status[quiz_id] = {
        "status": status,
        "message": message,
        "result": result
    }

async def generate_quiz_background(
    quiz_id: int,
    document_id: Optional[int],
    content: Optional[str],
    user_id: int,
    difficulty: DifficultyLevel,
    num_questions: int,
    topics: Optional[List[str]],
    title: Optional[str],
    db: Session
):
    """Background task to generate quiz."""
    try:
        # Get OpenAI API key from environment
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            update_generation_status(quiz_id, "failed", "OpenAI API key not configured")
            return
        
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        update_generation_status(quiz_id, "generating", "Starting quiz generation...")
        
        if document_id:
            # Generate from document
            result = await quiz_service.generate_quiz_from_document(
                document_id=document_id,
                user_id=user_id,
                difficulty=difficulty,
                num_questions=num_questions,
                topics=topics,
                title=title
            )
        else:
            # Generate from content
            if not content:
                update_generation_status(quiz_id, "failed", "No content provided for generation")
                return
            
            result = await quiz_service.generate_quiz_from_content(
                content=content,
                user_id=user_id,
                difficulty=difficulty,
                num_questions=num_questions,
                topics=topics,
                title=title or "Generated Quiz"
            )
        
        update_generation_status(quiz_id, "completed", "Quiz generation completed", result)
        
    except Exception as e:
        update_generation_status(quiz_id, "failed", f"Error: {str(e)}")

@router.post("/generate", response_model=QuizGenerationResponse)
async def generate_quiz(
    request: QuizGenerationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a quiz using AI from document content or provided text."""
    try:
        # Validate request
        if not request.document_id and not request.content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either document_id or content must be provided"
            )
        
        if request.document_id and request.content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Provide either document_id or content, not both"
            )
        
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI quiz generation service is not configured. Please set OPENAI_API_KEY environment variable."
            )
        
        # Create quiz service
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        # Start background generation
        background_tasks.add_task(
            generate_quiz_background,
            quiz_id=0,  # Will be updated after quiz creation
            document_id=request.document_id,
            content=request.content,
            user_id=current_user.id,
            difficulty=request.difficulty,
            num_questions=request.num_questions,
            topics=request.topics,
            title=request.title,
            db=db
        )
        
        # For now, return a placeholder response
        # In a real implementation, you'd create the quiz record first
        return QuizGenerationResponse(
            success=True,
            quiz_id=0,  # Placeholder
            num_questions=request.num_questions,
            generation_time=0.0,
            quality_score=0.0
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error starting quiz generation: {str(e)}"
        )

@router.post("/generate-from-document/{document_id}")
async def generate_quiz_from_document(
    document_id: int,
    difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE,
    num_questions: int = Field(5, ge=1, le=20),
    topics: Optional[List[str]] = None,
    title: Optional[str] = None,
    background_tasks: BackgroundTasks = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a quiz from a specific document."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI quiz generation service is not configured"
            )
        
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        # Generate quiz
        result = await quiz_service.generate_quiz_from_document(
            document_id=document_id,
            user_id=current_user.id,
            difficulty=difficulty,
            num_questions=num_questions,
            topics=topics,
            title=title
        )
        
        return result
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating quiz: {str(e)}"
        )

@router.post("/generate-from-content")
async def generate_quiz_from_content(
    content: str = Field(..., min_length=100, description="Content to generate quiz from"),
    difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE,
    num_questions: int = Field(5, ge=1, le=20),
    topics: Optional[List[str]] = None,
    title: str = "Generated Quiz",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a quiz from provided content."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI quiz generation service is not configured"
            )
        
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        # Generate quiz
        result = await quiz_service.generate_quiz_from_content(
            content=content,
            user_id=current_user.id,
            difficulty=difficulty,
            num_questions=num_questions,
            topics=topics,
            title=title
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating quiz: {str(e)}"
        )

@router.get("/status/{quiz_id}", response_model=QuizStatusResponse)
async def get_quiz_generation_status(
    quiz_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get the generation status of a quiz."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI quiz generation service is not configured"
            )
        
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        status_info = quiz_service.get_quiz_generation_status(quiz_id, current_user.id)
        
        if not status_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found"
            )
        
        return QuizStatusResponse(**status_info)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting quiz status: {str(e)}"
        )

@router.get("/my-quizzes", response_model=List[QuizInfo])
async def get_my_quizzes(
    limit: int = Field(50, ge=1, le=100),
    offset: int = Field(0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all quizzes for the current user."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI quiz generation service is not configured"
            )
        
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        quizzes = quiz_service.get_user_quizzes(current_user.id, limit, offset)
        
        return [QuizInfo(**quiz) for quiz in quizzes]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting quizzes: {str(e)}"
        )

@router.delete("/{quiz_id}")
async def delete_quiz(
    quiz_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a quiz."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI quiz generation service is not configured"
            )
        
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        success = quiz_service.delete_quiz(quiz_id, current_user.id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found or access denied"
            )
        
        return {"message": "Quiz deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting quiz: {str(e)}"
        )

@router.get("/statistics", response_model=QuizStatistics)
async def get_quiz_statistics(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get quiz generation statistics for the current user."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI quiz generation service is not configured"
            )
        
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        stats = quiz_service.get_quiz_statistics(current_user.id)
        
        return QuizStatistics(**stats)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting statistics: {str(e)}"
        )

@router.get("/health")
async def quiz_generation_health_check():
    """Health check for quiz generation service."""
    try:
        # Check if OpenAI API key is configured
        openai_api_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_api_key:
            return {
                "status": "unhealthy",
                "error": "OpenAI API key not configured",
                "service": "quiz_generation"
            }
        
        # Test AI service initialization
        from app.services.ai_service import AIQuizGenerator, AIModel
        ai_service = AIQuizGenerator(openai_api_key, AIModel.OPENAI_GPT35)
        model_info = ai_service.get_model_info()
        
        return {
            "status": "healthy",
            "service": "quiz_generation",
            "model_info": model_info,
            "openai_configured": True
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "service": "quiz_generation"
        }
