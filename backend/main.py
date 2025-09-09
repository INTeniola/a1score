from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, documents, study_sessions, rag, quiz_generation, content_explanation
from app.core.config import settings
from app.core.database import engine
from app.models import user, document, document_chunk, study_session, quiz, quiz_attempt, user_progress, explanation

# Create database tables
from app.core.database import Base
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="A1Score API",
    description="Authentication API for A1Score application",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(study_sessions.router, prefix="/api/study-sessions", tags=["study-sessions"])
app.include_router(rag.router, prefix="/api/rag", tags=["rag"])
app.include_router(quiz_generation.router, prefix="/api/quiz-generation", tags=["quiz-generation"])
app.include_router(content_explanation.router, prefix="/api/explanations", tags=["content-explanation"])

@app.get("/")
async def root():
    return {"message": "A1Score API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
