import logging
import time
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models.explanation import ContentExplanation, LearningPath, ExplanationFeedback, ExplanationType, ComplexityLevel, ExplanationStatus
from app.models.document import Document
from app.models.user import User
from app.services.feynman_explainer import FeynmanExplainer
from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)

class ContentExplanationService:
    """Service for generating content explanations using the Feynman Technique and RAG integration."""
    
    def __init__(self, db: Session, openai_api_key: Optional[str] = None):
        """
        Initialize the content explanation service.
        
        Args:
            db: Database session
            openai_api_key: OpenAI API key for AI-powered explanations
        """
        self.db = db
        self.feynman_explainer = FeynmanExplainer(openai_api_key)
        self.rag_service = RAGService(db)
    
    async def explain_content(
        self,
        content: str,
        user_id: int,
        explanation_type: ExplanationType = ExplanationType.FEYNMAN,
        complexity_level: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        document_id: Optional[int] = None,
        target_audience: str = "general",
        use_rag_context: bool = True
    ) -> Dict[str, Any]:
        """
        Generate a content explanation using the Feynman Technique.
        
        Args:
            content: Content to explain
            user_id: ID of the user requesting the explanation
            explanation_type: Type of explanation to generate
            complexity_level: Target complexity level
            document_id: Optional document ID for context
            target_audience: Target audience for the explanation
            use_rag_context: Whether to use RAG for additional context
            
        Returns:
            Dictionary with explanation results
        """
        try:
            # Create explanation record
            explanation = ContentExplanation(
                user_id=user_id,
                document_id=document_id,
                source_content=content,
                explanation_type=explanation_type,
                complexity_level=complexity_level,
                simplified_explanation="",  # Will be populated
                key_concepts=[],
                analogies=[],
                step_by_step_breakdown=[],
                status=ExplanationStatus.PENDING,
                generation_model="feynman_explainer"
            )
            
            self.db.add(explanation)
            self.db.commit()
            self.db.refresh(explanation)
            
            # Update status to generating
            explanation.status = ExplanationStatus.GENERATING
            self.db.commit()
            
            try:
                # Get additional context from RAG if requested
                enhanced_content = content
                if use_rag_context and document_id:
                    rag_context = await self._get_rag_context(document_id, content, user_id)
                    if rag_context:
                        enhanced_content = f"{content}\n\nAdditional context:\n{rag_context}"
                
                # Generate explanation using Feynman Technique
                start_time = time.time()
                explanation_result = self.feynman_explainer.explain_content(
                    content=enhanced_content,
                    complexity_level=complexity_level.value,
                    target_audience=target_audience,
                    use_ai=True
                )
                generation_time = time.time() - start_time
                
                # Update explanation with results
                explanation.simplified_explanation = explanation_result["simplified_explanation"]
                explanation.key_concepts = explanation_result["key_concepts"]
                explanation.analogies = explanation_result["analogies"]
                explanation.step_by_step_breakdown = explanation_result["step_by_step_breakdown"]
                explanation.status = ExplanationStatus.COMPLETED
                explanation.generation_time = generation_time
                explanation.readability_score = explanation_result["quality_metrics"].get("explanation_readability", 0)
                explanation.complexity_reduction = explanation_result["quality_metrics"].get("complexity_reduction", 0)
                
                self.db.commit()
                
                # Create learning path
                learning_path = await self._create_learning_path(explanation, user_id)
                
                logger.info(f"Successfully generated explanation {explanation.id} for user {user_id}")
                
                return {
                    "success": True,
                    "explanation_id": explanation.id,
                    "simplified_explanation": explanation.simplified_explanation,
                    "key_concepts": explanation.key_concepts,
                    "analogies": explanation.analogies,
                    "step_by_step_breakdown": explanation.step_by_step_breakdown,
                    "learning_path_id": learning_path.id if learning_path else None,
                    "quality_metrics": explanation_result["quality_metrics"],
                    "generation_time": generation_time
                }
                
            except Exception as e:
                # Update status to failed
                explanation.status = ExplanationStatus.FAILED
                self.db.commit()
                
                logger.error(f"Error generating explanation: {e}")
                raise
        
        except Exception as e:
            logger.error(f"Error in content explanation service: {e}")
            raise
    
    async def _get_rag_context(self, document_id: int, content: str, user_id: int) -> Optional[str]:
        """Get additional context from RAG system."""
        try:
            # Extract key terms from content for RAG search
            key_terms = self._extract_key_terms(content)
            
            if not key_terms:
                return None
            
            # Search for relevant content using RAG
            search_query = " ".join(key_terms[:3])  # Use top 3 terms
            relevant_chunks = self.rag_service.search_documents(
                query=search_query,
                user_id=user_id,
                limit=3,
                document_ids=[document_id]
            )
            
            if relevant_chunks:
                # Combine relevant chunks
                context = " ".join([chunk['content'] for chunk in relevant_chunks])
                return context
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting RAG context: {e}")
            return None
    
    def _extract_key_terms(self, content: str) -> List[str]:
        """Extract key terms from content for RAG search."""
        try:
            # Simple key term extraction
            import re
            from nltk.tokenize import word_tokenize
            from nltk.corpus import stopwords
            
            # Remove stopwords and get meaningful terms
            stop_words = set(stopwords.words('english'))
            words = word_tokenize(content.lower())
            meaningful_words = [word for word in words if word.isalpha() and word not in stop_words and len(word) > 3]
            
            # Count frequency and return most common
            from collections import Counter
            word_freq = Counter(meaningful_words)
            return [word for word, freq in word_freq.most_common(5)]
            
        except Exception as e:
            logger.error(f"Error extracting key terms: {e}")
            return []
    
    async def _create_learning_path(self, explanation: ContentExplanation, user_id: int) -> Optional[LearningPath]:
        """Create a learning path from the explanation."""
        try:
            # Create learning path
            learning_path = LearningPath(
                explanation_id=explanation.id,
                user_id=user_id,
                path_name=f"Learning Path: {explanation.explanation_type.value.title()}",
                path_description=f"Step-by-step learning path for understanding the content",
                steps=explanation.step_by_step_breakdown,
                prerequisites=[],
                learning_objectives=[f"Understand {concept['term']}" for concept in explanation.key_concepts[:3]],
                estimated_duration=sum(step.get('estimated_time', 5) for step in explanation.step_by_step_breakdown)
            )
            
            self.db.add(learning_path)
            self.db.commit()
            self.db.refresh(learning_path)
            
            return learning_path
            
        except Exception as e:
            logger.error(f"Error creating learning path: {e}")
            return None
    
    def get_explanation(self, explanation_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """Get an explanation by ID."""
        try:
            explanation = self.db.query(ContentExplanation).filter(
                ContentExplanation.id == explanation_id,
                ContentExplanation.user_id == user_id
            ).first()
            
            if not explanation:
                return None
            
            # Increment usage count
            explanation.usage_count += 1
            self.db.commit()
            
            return {
                "id": explanation.id,
                "simplified_explanation": explanation.simplified_explanation,
                "key_concepts": explanation.key_concepts,
                "analogies": explanation.analogies,
                "step_by_step_breakdown": explanation.step_by_step_breakdown,
                "explanation_type": explanation.explanation_type.value,
                "complexity_level": explanation.complexity_level.value,
                "readability_score": explanation.readability_score,
                "complexity_reduction": explanation.complexity_reduction,
                "user_rating": explanation.user_rating,
                "usage_count": explanation.usage_count,
                "created_at": explanation.created_at,
                "generation_time": explanation.generation_time
            }
            
        except Exception as e:
            logger.error(f"Error getting explanation: {e}")
            return None
    
    def get_user_explanations(self, user_id: int, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Get all explanations for a user."""
        try:
            explanations = self.db.query(ContentExplanation).filter(
                ContentExplanation.user_id == user_id
            ).offset(offset).limit(limit).order_by(ContentExplanation.created_at.desc()).all()
            
            explanation_list = []
            for explanation in explanations:
                explanation_info = {
                    "id": explanation.id,
                    "document_id": explanation.document_id,
                    "explanation_type": explanation.explanation_type.value,
                    "complexity_level": explanation.complexity_level.value,
                    "status": explanation.status.value,
                    "readability_score": explanation.readability_score,
                    "complexity_reduction": explanation.complexity_reduction,
                    "user_rating": explanation.user_rating,
                    "usage_count": explanation.usage_count,
                    "created_at": explanation.created_at,
                    "generation_time": explanation.generation_time
                }
                explanation_list.append(explanation_info)
            
            return explanation_list
            
        except Exception as e:
            logger.error(f"Error getting user explanations: {e}")
            return []
    
    def update_learning_path_progress(self, learning_path_id: int, user_id: int, completed_step: int) -> bool:
        """Update learning path progress."""
        try:
            learning_path = self.db.query(LearningPath).filter(
                LearningPath.id == learning_path_id,
                LearningPath.user_id == user_id
            ).first()
            
            if not learning_path:
                return False
            
            # Update completed steps
            if completed_step not in learning_path.completed_steps:
                learning_path.completed_steps.append(completed_step)
            
            # Update current step
            if completed_step >= learning_path.current_step:
                learning_path.current_step = completed_step + 1
            
            # Calculate progress percentage
            total_steps = len(learning_path.steps)
            completed_count = len(learning_path.completed_steps)
            learning_path.progress_percentage = (completed_count / total_steps) * 100 if total_steps > 0 else 0
            
            self.db.commit()
            
            logger.info(f"Updated learning path {learning_path_id} progress: {learning_path.progress_percentage:.1f}%")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating learning path progress: {e}")
            return False
    
    def get_learning_paths(self, user_id: int, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Get learning paths for a user."""
        try:
            learning_paths = self.db.query(LearningPath).filter(
                LearningPath.user_id == user_id,
                LearningPath.is_active == True
            ).offset(offset).limit(limit).order_by(LearningPath.created_at.desc()).all()
            
            path_list = []
            for path in learning_paths:
                path_info = {
                    "id": path.id,
                    "explanation_id": path.explanation_id,
                    "path_name": path.path_name,
                    "path_description": path.path_description,
                    "current_step": path.current_step,
                    "progress_percentage": path.progress_percentage,
                    "estimated_duration": path.estimated_duration,
                    "created_at": path.created_at,
                    "is_active": path.is_active
                }
                path_list.append(path_info)
            
            return path_list
            
        except Exception as e:
            logger.error(f"Error getting learning paths: {e}")
            return []
    
    def submit_feedback(self, explanation_id: int, user_id: int, feedback_data: Dict[str, Any]) -> bool:
        """Submit feedback for an explanation."""
        try:
            # Verify user has access to the explanation
            explanation = self.db.query(ContentExplanation).filter(
                ContentExplanation.id == explanation_id,
                ContentExplanation.user_id == user_id
            ).first()
            
            if not explanation:
                return False
            
            # Create feedback record
            feedback = ExplanationFeedback(
                explanation_id=explanation_id,
                user_id=user_id,
                rating=feedback_data.get("rating", 0),
                helpfulness_score=feedback_data.get("helpfulness_score", 0),
                clarity_score=feedback_data.get("clarity_score", 0),
                feedback_text=feedback_data.get("feedback_text", ""),
                was_too_simple=feedback_data.get("was_too_simple", False),
                was_too_complex=feedback_data.get("was_too_complex", False),
                needed_more_examples=feedback_data.get("needed_more_examples", False),
                needed_more_analogies=feedback_data.get("needed_more_analogies", False)
            )
            
            self.db.add(feedback)
            
            # Update explanation with average rating
            all_feedback = self.db.query(ExplanationFeedback).filter(
                ExplanationFeedback.explanation_id == explanation_id
            ).all()
            
            if all_feedback:
                avg_rating = sum(f.rating for f in all_feedback) / len(all_feedback)
                explanation.user_rating = avg_rating
            
            self.db.commit()
            
            logger.info(f"Submitted feedback for explanation {explanation_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error submitting feedback: {e}")
            return False
    
    def get_explanation_statistics(self, user_id: int) -> Dict[str, Any]:
        """Get explanation statistics for a user."""
        try:
            # Get all user explanations
            explanations = self.db.query(ContentExplanation).filter(
                ContentExplanation.user_id == user_id
            ).all()
            
            if not explanations:
                return {
                    "total_explanations": 0,
                    "average_rating": 0.0,
                    "average_readability": 0.0,
                    "complexity_distribution": {},
                    "explanation_type_distribution": {},
                    "total_usage": 0
                }
            
            # Calculate statistics
            total_explanations = len(explanations)
            
            # Average rating
            rated_explanations = [e for e in explanations if e.user_rating is not None]
            avg_rating = sum(e.user_rating for e in rated_explanations) / len(rated_explanations) if rated_explanations else 0.0
            
            # Average readability
            avg_readability = sum(e.readability_score for e in explanations if e.readability_score) / len(explanations)
            
            # Complexity distribution
            complexity_dist = {}
            for explanation in explanations:
                complexity = explanation.complexity_level.value
                complexity_dist[complexity] = complexity_dist.get(complexity, 0) + 1
            
            # Explanation type distribution
            type_dist = {}
            for explanation in explanations:
                exp_type = explanation.explanation_type.value
                type_dist[exp_type] = type_dist.get(exp_type, 0) + 1
            
            # Total usage
            total_usage = sum(e.usage_count for e in explanations)
            
            return {
                "total_explanations": total_explanations,
                "average_rating": round(avg_rating, 2),
                "average_readability": round(avg_readability, 2),
                "complexity_distribution": complexity_dist,
                "explanation_type_distribution": type_dist,
                "total_usage": total_usage
            }
            
        except Exception as e:
            logger.error(f"Error getting explanation statistics: {e}")
            return {}
    
    def delete_explanation(self, explanation_id: int, user_id: int) -> bool:
        """Delete an explanation."""
        try:
            explanation = self.db.query(ContentExplanation).filter(
                ContentExplanation.id == explanation_id,
                ContentExplanation.user_id == user_id
            ).first()
            
            if not explanation:
                return False
            
            self.db.delete(explanation)
            self.db.commit()
            
            logger.info(f"Deleted explanation {explanation_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting explanation: {e}")
            return False
