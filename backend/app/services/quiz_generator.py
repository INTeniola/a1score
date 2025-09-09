import logging
import time
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models.quiz import Quiz, DifficultyLevel, QuizGenerationStatus
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.services.ai_service import AIQuizGenerator, AIModel
from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)

class QuizGenerationService:
    """Service for generating AI-powered quizzes from documents."""
    
    def __init__(self, db: Session, openai_api_key: Optional[str] = None):
        """
        Initialize the quiz generation service.
        
        Args:
            db: Database session
            openai_api_key: OpenAI API key for AI generation
        """
        self.db = db
        self.openai_api_key = openai_api_key
        self.ai_generator = AIQuizGenerator(openai_api_key, AIModel.OPENAI_GPT35)
        self.rag_service = RAGService(db)
    
    async def generate_quiz_from_document(
        self,
        document_id: int,
        user_id: int,
        difficulty: DifficultyLevel,
        num_questions: int = 5,
        topics: Optional[List[str]] = None,
        title: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a quiz from a document using AI.
        
        Args:
            document_id: ID of the document to generate quiz from
            user_id: ID of the user requesting the quiz
            difficulty: Difficulty level for the quiz
            num_questions: Number of questions to generate
            topics: Optional list of topics to focus on
            title: Optional custom title for the quiz
            
        Returns:
            Dictionary with generation results
        """
        try:
            # Verify user owns the document
            document = self.db.query(Document).filter(
                Document.id == document_id,
                Document.user_id == user_id
            ).first()
            
            if not document:
                raise ValueError("Document not found or access denied")
            
            # Create quiz record with pending status
            quiz = Quiz(
                document_id=document_id,
                title=title or f"Quiz: {document.title}",
                questions=[],  # Will be populated after generation
                difficulty_level=difficulty,
                is_ai_generated=True,
                generation_status=QuizGenerationStatus.PENDING,
                generation_model=self.ai_generator.model.value
            )
            
            self.db.add(quiz)
            self.db.commit()
            self.db.refresh(quiz)
            
            # Update status to generating
            quiz.generation_status = QuizGenerationStatus.GENERATING
            self.db.commit()
            
            try:
                # Get document content
                content = await self._get_document_content(document_id, topics)
                
                if not content:
                    raise ValueError("No content available for quiz generation")
                
                # Generate questions using AI
                start_time = time.time()
                generated_questions = self.ai_generator.generate_quiz_questions(
                    content=content,
                    difficulty=difficulty.value,
                    num_questions=num_questions,
                    topics=topics
                )
                generation_time = time.time() - start_time
                
                if not generated_questions:
                    raise ValueError("No questions were generated")
                
                # Update quiz with generated questions
                quiz.questions = generated_questions
                quiz.generation_status = QuizGenerationStatus.COMPLETED
                quiz.generation_time = generation_time
                quiz.generation_metadata = {
                    "num_questions_requested": num_questions,
                    "num_questions_generated": len(generated_questions),
                    "topics": topics,
                    "content_length": len(content),
                    "average_quality_score": sum(q.get('quality_score', 0) for q in generated_questions) / len(generated_questions)
                }
                
                self.db.commit()
                
                logger.info(f"Successfully generated quiz {quiz.id} with {len(generated_questions)} questions")
                
                return {
                    "success": True,
                    "quiz_id": quiz.id,
                    "num_questions": len(generated_questions),
                    "generation_time": generation_time,
                    "quality_score": quiz.generation_metadata["average_quality_score"]
                }
                
            except Exception as e:
                # Update status to failed
                quiz.generation_status = QuizGenerationStatus.FAILED
                quiz.generation_metadata = {"error": str(e)}
                self.db.commit()
                
                logger.error(f"Error generating quiz: {e}")
                raise
        
        except Exception as e:
            logger.error(f"Error in quiz generation service: {e}")
            raise
    
    async def generate_quiz_from_content(
        self,
        content: str,
        user_id: int,
        difficulty: DifficultyLevel,
        num_questions: int = 5,
        topics: Optional[List[str]] = None,
        title: str = "Generated Quiz"
    ) -> Dict[str, Any]:
        """
        Generate a quiz directly from content (without a document).
        
        Args:
            content: Text content to generate quiz from
            user_id: ID of the user requesting the quiz
            difficulty: Difficulty level for the quiz
            num_questions: Number of questions to generate
            topics: Optional list of topics to focus on
            title: Title for the quiz
            
        Returns:
            Dictionary with generation results
        """
        try:
            # Create quiz record with pending status
            quiz = Quiz(
                document_id=None,  # No associated document
                title=title,
                questions=[],  # Will be populated after generation
                difficulty_level=difficulty,
                is_ai_generated=True,
                generation_status=QuizGenerationStatus.PENDING,
                generation_model=self.ai_generator.model.value
            )
            
            self.db.add(quiz)
            self.db.commit()
            self.db.refresh(quiz)
            
            # Update status to generating
            quiz.generation_status = QuizGenerationStatus.GENERATING
            self.db.commit()
            
            try:
                # Generate questions using AI
                start_time = time.time()
                generated_questions = self.ai_generator.generate_quiz_questions(
                    content=content,
                    difficulty=difficulty.value,
                    num_questions=num_questions,
                    topics=topics
                )
                generation_time = time.time() - start_time
                
                if not generated_questions:
                    raise ValueError("No questions were generated")
                
                # Update quiz with generated questions
                quiz.questions = generated_questions
                quiz.generation_status = QuizGenerationStatus.COMPLETED
                quiz.generation_time = generation_time
                quiz.generation_metadata = {
                    "num_questions_requested": num_questions,
                    "num_questions_generated": len(generated_questions),
                    "topics": topics,
                    "content_length": len(content),
                    "average_quality_score": sum(q.get('quality_score', 0) for q in generated_questions) / len(generated_questions)
                }
                
                self.db.commit()
                
                logger.info(f"Successfully generated standalone quiz {quiz.id} with {len(generated_questions)} questions")
                
                return {
                    "success": True,
                    "quiz_id": quiz.id,
                    "num_questions": len(generated_questions),
                    "generation_time": generation_time,
                    "quality_score": quiz.generation_metadata["average_quality_score"]
                }
                
            except Exception as e:
                # Update status to failed
                quiz.generation_status = QuizGenerationStatus.FAILED
                quiz.generation_metadata = {"error": str(e)}
                self.db.commit()
                
                logger.error(f"Error generating standalone quiz: {e}")
                raise
        
        except Exception as e:
            logger.error(f"Error in standalone quiz generation: {e}")
            raise
    
    async def _get_document_content(self, document_id: int, topics: Optional[List[str]] = None) -> str:
        """
        Get content from a document, optionally filtered by topics.
        
        Args:
            document_id: ID of the document
            topics: Optional list of topics to focus on
            
        Returns:
            Document content as string
        """
        try:
            # Get document
            document = self.db.query(Document).filter(Document.id == document_id).first()
            if not document:
                return ""
            
            # If topics are specified, use RAG to get relevant content
            if topics:
                # Search for relevant chunks
                search_query = " ".join(topics)
                relevant_chunks = self.rag_service.search_documents(
                    query=search_query,
                    user_id=document.user_id,
                    limit=10,
                    document_ids=[document_id]
                )
                
                if relevant_chunks:
                    # Combine relevant chunks
                    content = " ".join([chunk['content'] for chunk in relevant_chunks])
                    return content
            
            # Fallback to document content or chunks
            if document.content:
                return document.content
            
            # Get chunks if available
            chunks = self.db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document_id
            ).order_by(DocumentChunk.chunk_index).all()
            
            if chunks:
                content = " ".join([chunk.content for chunk in chunks])
                return content
            
            return ""
            
        except Exception as e:
            logger.error(f"Error getting document content: {e}")
            return ""
    
    def get_quiz_generation_status(self, quiz_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Get the generation status of a quiz.
        
        Args:
            quiz_id: ID of the quiz
            user_id: ID of the user requesting status
            
        Returns:
            Dictionary with generation status or None if not found
        """
        try:
            # Get quiz (check if user has access through document ownership)
            quiz = self.db.query(Quiz).join(Document).filter(
                Quiz.id == quiz_id,
                Document.user_id == user_id
            ).first()
            
            if not quiz:
                return None
            
            return {
                "quiz_id": quiz.id,
                "status": quiz.generation_status.value,
                "is_ai_generated": quiz.is_ai_generated,
                "generation_model": quiz.generation_model,
                "generation_time": quiz.generation_time,
                "generation_metadata": quiz.generation_metadata,
                "quality_score": quiz.quality_score,
                "num_questions": len(quiz.questions) if quiz.questions else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting quiz generation status: {e}")
            return None
    
    def get_user_quizzes(self, user_id: int, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """
        Get all quizzes for a user.
        
        Args:
            user_id: ID of the user
            limit: Maximum number of quizzes to return
            offset: Number of quizzes to skip
            
        Returns:
            List of quiz information
        """
        try:
            quizzes = self.db.query(Quiz).join(Document).filter(
                Document.user_id == user_id
            ).offset(offset).limit(limit).all()
            
            quiz_list = []
            for quiz in quizzes:
                quiz_info = {
                    "id": quiz.id,
                    "title": quiz.title,
                    "document_id": quiz.document_id,
                    "difficulty_level": quiz.difficulty_level.value,
                    "is_ai_generated": quiz.is_ai_generated,
                    "generation_status": quiz.generation_status.value if quiz.generation_status else None,
                    "num_questions": len(quiz.questions) if quiz.questions else 0,
                    "created_at": quiz.created_at,
                    "is_active": quiz.is_active,
                    "quality_score": quiz.quality_score
                }
                quiz_list.append(quiz_info)
            
            return quiz_list
            
        except Exception as e:
            logger.error(f"Error getting user quizzes: {e}")
            return []
    
    def delete_quiz(self, quiz_id: int, user_id: int) -> bool:
        """
        Delete a quiz.
        
        Args:
            quiz_id: ID of the quiz to delete
            user_id: ID of the user requesting deletion
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Get quiz (check if user has access through document ownership)
            quiz = self.db.query(Quiz).join(Document).filter(
                Quiz.id == quiz_id,
                Document.user_id == user_id
            ).first()
            
            if not quiz:
                return False
            
            self.db.delete(quiz)
            self.db.commit()
            
            logger.info(f"Deleted quiz {quiz_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting quiz: {e}")
            return False
    
    def get_quiz_statistics(self, user_id: int) -> Dict[str, Any]:
        """
        Get quiz generation statistics for a user.
        
        Args:
            user_id: ID of the user
            
        Returns:
            Dictionary with statistics
        """
        try:
            # Get all user quizzes
            quizzes = self.db.query(Quiz).join(Document).filter(
                Document.user_id == user_id
            ).all()
            
            if not quizzes:
                return {
                    "total_quizzes": 0,
                    "ai_generated_quizzes": 0,
                    "average_quality_score": 0.0,
                    "difficulty_distribution": {},
                    "generation_success_rate": 0.0
                }
            
            # Calculate statistics
            total_quizzes = len(quizzes)
            ai_generated = sum(1 for q in quizzes if q.is_ai_generated)
            
            # Quality scores
            quality_scores = [q.quality_score for q in quizzes if q.quality_score is not None]
            avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0.0
            
            # Difficulty distribution
            difficulty_dist = {}
            for quiz in quizzes:
                diff = quiz.difficulty_level.value
                difficulty_dist[diff] = difficulty_dist.get(diff, 0) + 1
            
            # Generation success rate
            completed_generations = sum(1 for q in quizzes if q.generation_status == QuizGenerationStatus.COMPLETED)
            total_generations = sum(1 for q in quizzes if q.is_ai_generated)
            success_rate = completed_generations / total_generations if total_generations > 0 else 0.0
            
            return {
                "total_quizzes": total_quizzes,
                "ai_generated_quizzes": ai_generated,
                "average_quality_score": round(avg_quality, 3),
                "difficulty_distribution": difficulty_dist,
                "generation_success_rate": round(success_rate, 3),
                "model_info": self.ai_generator.get_model_info()
            }
            
        except Exception as e:
            logger.error(f"Error getting quiz statistics: {e}")
            return {}
