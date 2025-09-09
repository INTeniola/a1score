from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.core.database import get_db
from app.models.study_session import StudySession
from app.models.user import User
from app.utils.dependencies import get_current_active_user

router = APIRouter()

# Pydantic models
class StudySessionCreate(BaseModel):
    duration: float
    topics_covered: List[str] = []
    notes: Optional[str] = None
    efficiency_score: Optional[float] = None

class StudySessionResponse(BaseModel):
    id: int
    user_id: int
    duration: float
    topics_covered: List[str]
    session_date: datetime
    notes: Optional[str] = None
    efficiency_score: Optional[float] = None
    
    class Config:
        from_attributes = True

class StudySessionUpdate(BaseModel):
    duration: Optional[float] = None
    topics_covered: Optional[List[str]] = None
    notes: Optional[str] = None
    efficiency_score: Optional[float] = None

@router.post("/", response_model=StudySessionResponse)
async def create_study_session(
    session_data: StudySessionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new study session"""
    db_session = StudySession(
        user_id=current_user.id,
        duration=session_data.duration,
        topics_covered=session_data.topics_covered,
        notes=session_data.notes,
        efficiency_score=session_data.efficiency_score
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

@router.get("/", response_model=List[StudySessionResponse])
async def get_user_study_sessions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """Get all study sessions for the current user"""
    sessions = db.query(StudySession).filter(
        StudySession.user_id == current_user.id
    ).offset(offset).limit(limit).all()
    return sessions

@router.get("/{session_id}", response_model=StudySessionResponse)
async def get_study_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific study session by ID"""
    session = db.query(StudySession).filter(
        StudySession.id == session_id,
        StudySession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Study session not found"
        )
    
    return session

@router.put("/{session_id}", response_model=StudySessionResponse)
async def update_study_session(
    session_id: int,
    session_data: StudySessionUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a study session"""
    session = db.query(StudySession).filter(
        StudySession.id == session_id,
        StudySession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Study session not found"
        )
    
    if session_data.duration is not None:
        session.duration = session_data.duration
    if session_data.topics_covered is not None:
        session.topics_covered = session_data.topics_covered
    if session_data.notes is not None:
        session.notes = session_data.notes
    if session_data.efficiency_score is not None:
        session.efficiency_score = session_data.efficiency_score
    
    db.commit()
    db.refresh(session)
    return session

@router.delete("/{session_id}")
async def delete_study_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a study session"""
    session = db.query(StudySession).filter(
        StudySession.id == session_id,
        StudySession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Study session not found"
        )
    
    db.delete(session)
    db.commit()
    return {"message": "Study session deleted successfully"}

@router.get("/stats/summary")
async def get_study_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get study statistics for the current user"""
    sessions = db.query(StudySession).filter(
        StudySession.user_id == current_user.id
    ).all()
    
    if not sessions:
        return {
            "total_sessions": 0,
            "total_study_time": 0.0,
            "average_session_duration": 0.0,
            "topics_studied": [],
            "average_efficiency": 0.0
        }
    
    total_sessions = len(sessions)
    total_study_time = sum(session.duration for session in sessions)
    average_duration = total_study_time / total_sessions if total_sessions > 0 else 0
    
    # Get all unique topics
    all_topics = set()
    for session in sessions:
        all_topics.update(session.topics_covered)
    
    # Calculate average efficiency
    efficiency_scores = [s.efficiency_score for s in sessions if s.efficiency_score is not None]
    average_efficiency = sum(efficiency_scores) / len(efficiency_scores) if efficiency_scores else 0
    
    return {
        "total_sessions": total_sessions,
        "total_study_time": round(total_study_time, 2),
        "average_session_duration": round(average_duration, 2),
        "topics_studied": list(all_topics),
        "average_efficiency": round(average_efficiency, 2)
    }
