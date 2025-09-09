from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
import os
import uuid
import aiofiles
from pathlib import Path

from app.core.database import get_db
from app.models.user import User
from app.models.document import Document, FileType
from app.utils.dependencies import get_current_active_user
from app.services.rag_service import RAGService
from app.services.document_processor import DocumentProcessor

router = APIRouter()

# Pydantic models
class SearchRequest(BaseModel):
    query: str
    limit: int = 10
    similarity_threshold: float = 0.7
    document_ids: Optional[List[int]] = None

class SearchResult(BaseModel):
    id: int
    document_id: int
    chunk_index: int
    content: str
    metadata: Dict[str, Any]
    document_title: str
    file_type: str
    similarity: float

class ProcessingStatus(BaseModel):
    document_id: int
    status: str  # "processing", "completed", "error"
    progress: int  # 0-100
    message: str
    result: Optional[Dict[str, Any]] = None

class RAGStats(BaseModel):
    vector_store: Dict[str, Any]
    user_specific: Dict[str, Any]
    embeddings_model: Dict[str, Any]

# Global processing status tracking (in production, use Redis or database)
processing_status: Dict[int, ProcessingStatus] = {}

# File upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

def update_processing_status(document_id: int, status: str, progress: int, message: str, result: Optional[Dict] = None):
    """Update processing status for a document."""
    processing_status[document_id] = ProcessingStatus(
        document_id=document_id,
        status=status,
        progress=progress,
        message=message,
        result=result
    )

async def process_document_background(
    document_id: int,
    file_path: str,
    file_type: FileType,
    db: Session
):
    """Background task to process document for RAG."""
    try:
        rag_service = RAGService(db)
        
        def progress_callback(progress: int, message: str):
            update_processing_status(document_id, "processing", progress, message)
        
        result = await rag_service.process_document_for_rag(
            document_id=document_id,
            file_path=file_path,
            file_type=file_type,
            progress_callback=progress_callback
        )
        
        update_processing_status(document_id, "completed", 100, "Processing completed", result)
        
    except Exception as e:
        update_processing_status(document_id, "error", -1, f"Error: {str(e)}")

@router.post("/upload-and-process")
async def upload_and_process_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload a document and process it for RAG in the background."""
    try:
        # Validate file type
        file_extension = Path(file.filename).suffix.lower()
        file_type_mapping = {
            '.pdf': FileType.PDF,
            '.docx': FileType.DOCX,
            '.txt': FileType.TXT,
            '.md': FileType.MD,
            '.html': FileType.HTML
        }
        
        if file_extension not in file_type_mapping:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type: {file_extension}"
            )
        
        file_type = file_type_mapping[file_extension]
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        filename = f"{file_id}{file_extension}"
        file_path = UPLOAD_DIR / filename
        
        # Save uploaded file
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Create document record
        document = Document(
            title=file.filename,
            content="",  # Will be populated during processing
            user_id=current_user.id,
            file_type=file_type,
            file_size=len(content),
            file_path=str(file_path)
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Start background processing
        background_tasks.add_task(
            process_document_background,
            document.id,
            str(file_path),
            file_type,
            db
        )
        
        # Initialize processing status
        update_processing_status(document.id, "processing", 0, "Upload completed, starting processing...")
        
        return {
            "message": "Document uploaded successfully",
            "document_id": document.id,
            "filename": file.filename,
            "file_type": file_type.value,
            "file_size": len(content),
            "status": "processing"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading document: {str(e)}"
        )

@router.get("/processing-status/{document_id}")
async def get_processing_status(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get the processing status of a document."""
    try:
        # Verify user owns the document
        document = db.query(Document).filter(
            Document.id == document_id,
            Document.user_id == current_user.id
        ).first()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Get processing status
        status = processing_status.get(document_id)
        if not status:
            return {
                "document_id": document_id,
                "status": "not_found",
                "progress": 0,
                "message": "No processing status found"
            }
        
        return status.dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting processing status: {str(e)}"
        )

@router.post("/search", response_model=List[SearchResult])
async def search_documents(
    search_request: SearchRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Search for relevant document chunks using semantic search."""
    try:
        rag_service = RAGService(db)
        
        results = rag_service.search_documents(
            query=search_request.query,
            user_id=current_user.id,
            limit=search_request.limit,
            similarity_threshold=search_request.similarity_threshold,
            document_ids=search_request.document_ids
        )
        
        return [SearchResult(**result) for result in results]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching documents: {str(e)}"
        )

@router.get("/documents/{document_id}/chunks")
async def get_document_chunks(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all chunks for a specific document."""
    try:
        rag_service = RAGService(db)
        
        chunks = rag_service.get_document_chunks(document_id, current_user.id)
        
        return {
            "document_id": document_id,
            "chunks": chunks,
            "total_chunks": len(chunks)
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting document chunks: {str(e)}"
        )

@router.delete("/documents/{document_id}")
async def delete_document_from_rag(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a document and all its chunks from the RAG system."""
    try:
        rag_service = RAGService(db)
        
        success = rag_service.delete_document_from_rag(document_id, current_user.id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found or access denied"
            )
        
        # Remove from processing status if exists
        if document_id in processing_status:
            del processing_status[document_id]
        
        return {"message": "Document deleted from RAG system successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting document: {str(e)}"
        )

@router.post("/documents/{document_id}/reindex")
async def reindex_document(
    document_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Reindex a document (reprocess and update embeddings)."""
    try:
        rag_service = RAGService(db)
        
        # Start background reindexing
        background_tasks.add_task(
            process_document_background,
            document_id,
            "",  # Will be retrieved from database
            None,  # Will be retrieved from database
            db
        )
        
        update_processing_status(document_id, "processing", 0, "Starting reindexing...")
        
        return {
            "message": "Document reindexing started",
            "document_id": document_id,
            "status": "processing"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error starting reindexing: {str(e)}"
        )

@router.get("/stats", response_model=RAGStats)
async def get_rag_statistics(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get RAG system statistics."""
    try:
        rag_service = RAGService(db)
        
        stats = rag_service.get_rag_statistics(current_user.id)
        
        return RAGStats(**stats)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting RAG statistics: {str(e)}"
        )

@router.get("/health")
async def rag_health_check():
    """Health check for RAG system."""
    try:
        # Test embeddings service
        from app.services.embeddings import EmbeddingsService
        embeddings_service = EmbeddingsService()
        test_embedding = embeddings_service.generate_embedding("test")
        
        return {
            "status": "healthy",
            "embeddings_service": "operational",
            "embedding_dimension": len(test_embedding),
            "model_info": embeddings_service.get_model_info()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
