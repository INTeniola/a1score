from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import os

from app.core.database import get_db
from app.models.user import User
from app.models.explanation import ExplanationType, ComplexityLevel, ExplanationStatus
from app.utils.dependencies import get_current_active_user
from app.services.content_explainer import ContentExplanationService

router = APIRouter()

# Pydantic models
class ExplanationRequest(BaseModel):
    content: str = Field(..., min_length=50, description="Content to explain")
    explanation_type: ExplanationType = ExplanationType.FEYNMAN
    complexity_level: ComplexityLevel = ComplexityLevel.INTERMEDIATE
    document_id: Optional[int] = None
    target_audience: str = Field("general", description="Target audience for explanation")
    use_rag_context: bool = Field(True, description="Whether to use RAG for additional context")

class ExplanationResponse(BaseModel):
    success: bool
    explanation_id: int
    simplified_explanation: str
    key_concepts: List[Dict[str, Any]]
    analogies: List[Dict[str, Any]]
    step_by_step_breakdown: List[Dict[str, Any]]
    learning_path_id: Optional[int] = None
    quality_metrics: Dict[str, Any]
    generation_time: float

class LearningPathProgressUpdate(BaseModel):
    completed_step: int = Field(..., ge=0, description="Step number that was completed")

class ExplanationFeedbackRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="Overall rating (1-5)")
    helpfulness_score: int = Field(..., ge=1, le=5, description="Helpfulness score (1-5)")
    clarity_score: int = Field(..., ge=1, le=5, description="Clarity score (1-5)")
    feedback_text: Optional[str] = Field(None, description="Optional text feedback")
    was_too_simple: bool = Field(False, description="Was the explanation too simple?")
    was_too_complex: bool = Field(False, description="Was the explanation too complex?")
    needed_more_examples: bool = Field(False, description="Needed more examples?")
    needed_more_analogies: bool = Field(False, description="Needed more analogies?")

class ExplanationInfo(BaseModel):
    id: int
    document_id: Optional[int] = None
    explanation_type: str
    complexity_level: str
    status: str
    readability_score: Optional[float] = None
    complexity_reduction: Optional[float] = None
    user_rating: Optional[float] = None
    usage_count: int
    created_at: str
    generation_time: Optional[float] = None

class LearningPathInfo(BaseModel):
    id: int
    explanation_id: int
    path_name: str
    path_description: Optional[str] = None
    current_step: int
    progress_percentage: float
    estimated_duration: Optional[int] = None
    created_at: str
    is_active: bool

class ExplanationStatistics(BaseModel):
    total_explanations: int
    average_rating: float
    average_readability: float
    complexity_distribution: Dict[str, int]
    explanation_type_distribution: Dict[str, int]
    total_usage: int

# Global processing status tracking (in production, use Redis or database)
explanation_status: Dict[int, Dict[str, Any]] = {}

def update_explanation_status(explanation_id: int, status: str, message: str, result: Optional[Dict] = None):
    """Update explanation status for tracking."""
    explanation_status[explanation_id] = {
        "status": status,
        "message": message,
        "result": result
    }

async def explain_content_background(
    explanation_id: int,
    content: str,
    user_id: int,
    explanation_type: ExplanationType,
    complexity_level: ComplexityLevel,
    document_id: Optional[int],
    target_audience: str,
    use_rag_context: bool,
    db: Session
):
    """Background task to generate explanation."""
    try:
        # Get OpenAI API key from environment
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            update_explanation_status(explanation_id, "failed", "OpenAI API key not configured")
            return
        
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        update_explanation_status(explanation_id, "generating", "Starting explanation generation...")
        
        result = await explanation_service.explain_content(
            content=content,
            user_id=user_id,
            explanation_type=explanation_type,
            complexity_level=complexity_level,
            document_id=document_id,
            target_audience=target_audience,
            use_rag_context=use_rag_context
        )
        
        update_explanation_status(explanation_id, "completed", "Explanation generation completed", result)
        
    except Exception as e:
        update_explanation_status(explanation_id, "failed", f"Error: {str(e)}")

@router.post("/explain", response_model=ExplanationResponse)
async def explain_content(
    request: ExplanationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a content explanation using the Feynman Technique."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Content explanation service is not configured. Please set OPENAI_API_KEY environment variable."
            )
        
        # Create explanation service
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        # Generate explanation
        result = await explanation_service.explain_content(
            content=request.content,
            user_id=current_user.id,
            explanation_type=request.explanation_type,
            complexity_level=request.complexity_level,
            document_id=request.document_id,
            target_audience=request.target_audience,
            use_rag_context=request.use_rag_context
        )
        
        return ExplanationResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating explanation: {str(e)}"
        )

@router.get("/{explanation_id}")
async def get_explanation(
    explanation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific explanation by ID."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Content explanation service is not configured"
            )
        
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        explanation = explanation_service.get_explanation(explanation_id, current_user.id)
        
        if not explanation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Explanation not found"
            )
        
        return explanation
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting explanation: {str(e)}"
        )

@router.get("/", response_model=List[ExplanationInfo])
async def get_my_explanations(
    limit: int = Field(50, ge=1, le=100),
    offset: int = Field(0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all explanations for the current user."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Content explanation service is not configured"
            )
        
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        explanations = explanation_service.get_user_explanations(current_user.id, limit, offset)
        
        return [ExplanationInfo(**explanation) for explanation in explanations]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting explanations: {str(e)}"
        )

@router.get("/learning-paths/", response_model=List[LearningPathInfo])
async def get_learning_paths(
    limit: int = Field(50, ge=1, le=100),
    offset: int = Field(0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get learning paths for the current user."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Content explanation service is not configured"
            )
        
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        learning_paths = explanation_service.get_learning_paths(current_user.id, limit, offset)
        
        return [LearningPathInfo(**path) for path in learning_paths]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting learning paths: {str(e)}"
        )

@router.put("/learning-paths/{learning_path_id}/progress")
async def update_learning_path_progress(
    learning_path_id: int,
    progress_update: LearningPathProgressUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update learning path progress."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Content explanation service is not configured"
            )
        
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        success = explanation_service.update_learning_path_progress(
            learning_path_id, current_user.id, progress_update.completed_step
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Learning path not found"
            )
        
        return {"message": "Learning path progress updated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating learning path progress: {str(e)}"
        )

@router.post("/{explanation_id}/feedback")
async def submit_feedback(
    explanation_id: int,
    feedback: ExplanationFeedbackRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Submit feedback for an explanation."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Content explanation service is not configured"
            )
        
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        success = explanation_service.submit_feedback(
            explanation_id, current_user.id, feedback.dict()
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Explanation not found"
            )
        
        return {"message": "Feedback submitted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error submitting feedback: {str(e)}"
        )

@router.get("/statistics", response_model=ExplanationStatistics)
async def get_explanation_statistics(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get explanation statistics for the current user."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Content explanation service is not configured"
            )
        
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        stats = explanation_service.get_explanation_statistics(current_user.id)
        
        return ExplanationStatistics(**stats)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting statistics: {str(e)}"
        )

@router.delete("/{explanation_id}")
async def delete_explanation(
    explanation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete an explanation."""
    try:
        # Check OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Content explanation service is not configured"
            )
        
        explanation_service = ContentExplanationService(db, openai_api_key)
        
        success = explanation_service.delete_explanation(explanation_id, current_user.id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Explanation not found"
            )
        
        return {"message": "Explanation deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting explanation: {str(e)}"
        )

@router.get("/health")
async def explanation_health_check():
    """Health check for content explanation service."""
    try:
        # Check if OpenAI API key is configured
        openai_api_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_api_key:
            return {
                "status": "unhealthy",
                "error": "OpenAI API key not configured",
                "service": "content_explanation"
            }
        
        # Test Feynman explainer initialization
        from app.services.feynman_explainer import FeynmanExplainer
        explainer = FeynmanExplainer(openai_api_key)
        
        return {
            "status": "healthy",
            "service": "content_explanation",
            "openai_configured": True,
            "feynman_explainer": "operational"
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "service": "content_explanation"
        }
