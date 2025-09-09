import logging
import time
import json
import re
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
import openai
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import torch
import textstat
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
import spacy

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

logger = logging.getLogger(__name__)

class AIModel(Enum):
    OPENAI_GPT35 = "gpt-3.5-turbo"
    OPENAI_GPT4 = "gpt-4"
    HUGGINGFACE_FLAN = "google/flan-t5-large"
    HUGGINGFACE_BLOOM = "bigscience/bloom-560m"

class QuestionQuality(Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"

class AIQuizGenerator:
    """AI-powered quiz generation service using OpenAI and Hugging Face models."""
    
    def __init__(self, openai_api_key: Optional[str] = None, model: AIModel = AIModel.OPENAI_GPT35):
        """
        Initialize the AI quiz generator.
        
        Args:
            openai_api_key: OpenAI API key (required for OpenAI models)
            model: AI model to use for generation
        """
        self.model = model
        self.openai_client = None
        self.huggingface_pipeline = None
        self.nlp = None
        
        # Initialize OpenAI client if using OpenAI models
        if model in [AIModel.OPENAI_GPT35, AIModel.OPENAI_GPT4]:
            if not openai_api_key:
                raise ValueError("OpenAI API key is required for OpenAI models")
            openai.api_key = openai_api_key
            self.openai_client = openai.OpenAI(api_key=openai_api_key)
        
        # Initialize Hugging Face pipeline if using HF models
        elif model in [AIModel.HUGGINGFACE_FLAN, AIModel.HUGGINGFACE_BLOOM]:
            self._initialize_huggingface_model()
        
        # Initialize spaCy for text processing
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy English model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def _initialize_huggingface_model(self):
        """Initialize Hugging Face model pipeline."""
        try:
            if self.model == AIModel.HUGGINGFACE_FLAN:
                self.huggingface_pipeline = pipeline(
                    "text2text-generation",
                    model="google/flan-t5-large",
                    device=0 if torch.cuda.is_available() else -1
                )
            elif self.model == AIModel.HUGGINGFACE_BLOOM:
                self.huggingface_pipeline = pipeline(
                    "text-generation",
                    model="bigscience/bloom-560m",
                    device=0 if torch.cuda.is_available() else -1
                )
            
            logger.info(f"Hugging Face model {self.model.value} initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing Hugging Face model: {e}")
            raise
    
    def generate_quiz_questions(
        self, 
        content: str, 
        difficulty: str, 
        num_questions: int = 5,
        topics: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate quiz questions from document content.
        
        Args:
            content: Document content to generate questions from
            difficulty: Difficulty level (beginner, intermediate, advanced)
            num_questions: Number of questions to generate
            topics: Optional list of specific topics to focus on
            
        Returns:
            List of generated questions with metadata
        """
        try:
            start_time = time.time()
            
            # Preprocess content
            processed_content = self._preprocess_content(content)
            
            # Generate questions based on model type
            if self.model in [AIModel.OPENAI_GPT35, AIModel.OPENAI_GPT4]:
                questions = self._generate_with_openai(processed_content, difficulty, num_questions, topics)
            else:
                questions = self._generate_with_huggingface(processed_content, difficulty, num_questions, topics)
            
            # Validate and improve questions
            validated_questions = []
            for question in questions:
                validated_q = self._validate_and_improve_question(question, difficulty)
                if validated_q:
                    validated_questions.append(validated_q)
            
            generation_time = time.time() - start_time
            
            # Add metadata
            for question in validated_questions:
                question['generation_metadata'] = {
                    'model': self.model.value,
                    'generation_time': generation_time,
                    'difficulty': difficulty,
                    'content_length': len(content),
                    'topics': topics
                }
            
            logger.info(f"Generated {len(validated_questions)} questions in {generation_time:.2f} seconds")
            return validated_questions
            
        except Exception as e:
            logger.error(f"Error generating quiz questions: {e}")
            raise
    
    def _preprocess_content(self, content: str) -> str:
        """Preprocess content for better question generation."""
        # Remove excessive whitespace
        content = re.sub(r'\s+', ' ', content.strip())
        
        # Remove very short sentences (likely not useful for questions)
        sentences = sent_tokenize(content)
        filtered_sentences = [s for s in sentences if len(s.split()) >= 5]
        
        # Limit content length to avoid token limits
        max_length = 3000  # Conservative limit
        if len(content) > max_length:
            content = ' '.join(filtered_sentences[:max_length//50])  # Approximate sentence count
        
        return content
    
    def _generate_with_openai(self, content: str, difficulty: str, num_questions: int, topics: Optional[List[str]]) -> List[Dict[str, Any]]:
        """Generate questions using OpenAI API."""
        try:
            # Create prompt based on difficulty and topics
            prompt = self._create_openai_prompt(content, difficulty, num_questions, topics)
            
            response = self.openai_client.chat.completions.create(
                model=self.model.value,
                messages=[
                    {"role": "system", "content": "You are an expert quiz generator. Create high-quality multiple choice questions based on the provided content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.7,
                top_p=0.9
            )
            
            # Parse response
            questions_text = response.choices[0].message.content
            questions = self._parse_openai_response(questions_text)
            
            return questions
            
        except Exception as e:
            logger.error(f"Error generating questions with OpenAI: {e}")
            raise
    
    def _generate_with_huggingface(self, content: str, difficulty: str, num_questions: int, topics: Optional[List[str]]) -> List[Dict[str, Any]]:
        """Generate questions using Hugging Face models."""
        try:
            # Create prompt for Hugging Face model
            prompt = self._create_huggingface_prompt(content, difficulty, num_questions, topics)
            
            if self.model == AIModel.HUGGINGFACE_FLAN:
                # Use text2text generation
                response = self.huggingface_pipeline(
                    prompt,
                    max_length=1000,
                    num_return_sequences=1,
                    temperature=0.7,
                    do_sample=True
                )
            else:
                # Use text generation
                response = self.huggingface_pipeline(
                    prompt,
                    max_length=1000,
                    num_return_sequences=1,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=self.huggingface_pipeline.tokenizer.eos_token_id
                )
            
            # Parse response
            questions_text = response[0]['generated_text']
            questions = self._parse_huggingface_response(questions_text)
            
            return questions
            
        except Exception as e:
            logger.error(f"Error generating questions with Hugging Face: {e}")
            raise
    
    def _create_openai_prompt(self, content: str, difficulty: str, num_questions: int, topics: Optional[List[str]]) -> str:
        """Create prompt for OpenAI API."""
        topic_focus = f"Focus on these topics: {', '.join(topics)}" if topics else ""
        
        difficulty_guidance = {
            "beginner": "Create simple, straightforward questions that test basic understanding and recall.",
            "intermediate": "Create questions that require analysis and application of concepts.",
            "advanced": "Create complex questions that require synthesis, evaluation, and critical thinking."
        }
        
        prompt = f"""
        Generate {num_questions} high-quality multiple choice questions based on the following content:
        
        {content}
        
        {topic_focus}
        
        Difficulty Level: {difficulty.upper()}
        {difficulty_guidance.get(difficulty, "")}
        
        For each question, provide:
        1. A clear, well-formed question
        2. 4 answer options (A, B, C, D)
        3. The correct answer
        4. A brief explanation
        
        Format your response as JSON with this structure:
        {{
            "questions": [
                {{
                    "question": "Question text here?",
                    "options": {{
                        "A": "Option A",
                        "B": "Option B", 
                        "C": "Option C",
                        "D": "Option D"
                    }},
                    "correct_answer": "A",
                    "explanation": "Explanation of why this is correct"
                }}
            ]
        }}
        
        Ensure questions are:
        - Relevant to the content
        - Clear and unambiguous
        - Have only one correct answer
        - Include plausible distractors
        - Test understanding, not just memorization
        """
        
        return prompt
    
    def _create_huggingface_prompt(self, content: str, difficulty: str, num_questions: int, topics: Optional[List[str]]) -> str:
        """Create prompt for Hugging Face models."""
        topic_focus = f"Focus on: {', '.join(topics)}" if topics else ""
        
        prompt = f"""
        Generate {num_questions} multiple choice questions from this content:
        
        Content: {content[:1000]}...
        
        Difficulty: {difficulty}
        {topic_focus}
        
        Format: Question? A) Option1 B) Option2 C) Option3 D) Option4. Answer: X. Explanation: ...
        """
        
        return prompt
    
    def _parse_openai_response(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse OpenAI API response into structured questions."""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return data.get('questions', [])
            
            # Fallback: parse manually
            return self._parse_manual_format(response_text)
            
        except Exception as e:
            logger.error(f"Error parsing OpenAI response: {e}")
            return []
    
    def _parse_huggingface_response(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse Hugging Face model response into structured questions."""
        try:
            # Split by question patterns
            questions = []
            question_blocks = re.split(r'Question \d+:|Q\d+:', response_text)
            
            for block in question_blocks[1:]:  # Skip first empty block
                question = self._parse_single_question_hf(block)
                if question:
                    questions.append(question)
            
            return questions
            
        except Exception as e:
            logger.error(f"Error parsing Hugging Face response: {e}")
            return []
    
    def _parse_manual_format(self, text: str) -> List[Dict[str, Any]]:
        """Parse manually formatted questions."""
        questions = []
        
        # Split by question patterns
        question_blocks = re.split(r'\n\s*\d+\.|\n\s*Question \d+:', text)
        
        for block in question_blocks[1:]:  # Skip first empty block
            question = self._parse_single_question_manual(block)
            if question:
                questions.append(question)
        
        return questions
    
    def _parse_single_question_manual(self, block: str) -> Optional[Dict[str, Any]]:
        """Parse a single question from manual format."""
        try:
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            if len(lines) < 6:  # Need question + 4 options + answer
                return None
            
            question_text = lines[0]
            options = {}
            correct_answer = None
            explanation = ""
            
            # Parse options
            for line in lines[1:5]:
                if re.match(r'^[A-D]\)', line):
                    option_letter = line[0]
                    option_text = line[2:].strip()
                    options[option_letter] = option_text
            
            # Parse answer and explanation
            for line in lines[5:]:
                if line.startswith('Answer:') or line.startswith('Correct:'):
                    correct_answer = line.split(':')[1].strip()
                elif line.startswith('Explanation:'):
                    explanation = line.split(':', 1)[1].strip()
            
            if len(options) == 4 and correct_answer:
                return {
                    "question": question_text,
                    "options": options,
                    "correct_answer": correct_answer,
                    "explanation": explanation
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error parsing single question: {e}")
            return None
    
    def _parse_single_question_hf(self, block: str) -> Optional[Dict[str, Any]]:
        """Parse a single question from Hugging Face format."""
        try:
            # Extract question
            question_match = re.search(r'^(.+?)\?', block)
            if not question_match:
                return None
            
            question_text = question_match.group(1).strip()
            
            # Extract options
            options = {}
            option_pattern = r'([A-D])\)\s*([^A-D]+?)(?=[A-D]\)|$)'
            option_matches = re.findall(option_pattern, block)
            
            for letter, text in option_matches:
                options[letter] = text.strip()
            
            # Extract correct answer
            answer_match = re.search(r'Answer:\s*([A-D])', block)
            correct_answer = answer_match.group(1) if answer_match else None
            
            # Extract explanation
            explanation_match = re.search(r'Explanation:\s*(.+)', block)
            explanation = explanation_match.group(1).strip() if explanation_match else ""
            
            if len(options) == 4 and correct_answer:
                return {
                    "question": question_text,
                    "options": options,
                    "correct_answer": correct_answer,
                    "explanation": explanation
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error parsing Hugging Face question: {e}")
            return None
    
    def _validate_and_improve_question(self, question: Dict[str, Any], difficulty: str) -> Optional[Dict[str, Any]]:
        """Validate and improve a generated question."""
        try:
            # Basic validation
            if not self._is_valid_question(question):
                return None
            
            # Improve question quality
            improved_question = self._improve_question_quality(question, difficulty)
            
            # Calculate quality score
            quality_score = self._calculate_quality_score(improved_question, difficulty)
            improved_question['quality_score'] = quality_score
            
            return improved_question
            
        except Exception as e:
            logger.error(f"Error validating question: {e}")
            return None
    
    def _is_valid_question(self, question: Dict[str, Any]) -> bool:
        """Check if a question is valid."""
        required_fields = ['question', 'options', 'correct_answer']
        
        # Check required fields
        for field in required_fields:
            if field not in question or not question[field]:
                return False
        
        # Check question text
        if len(question['question'].split()) < 5:
            return False
        
        # Check options
        if not isinstance(question['options'], dict) or len(question['options']) != 4:
            return False
        
        # Check correct answer
        if question['correct_answer'] not in question['options']:
            return False
        
        # Check for duplicate options
        option_values = list(question['options'].values())
        if len(set(option_values)) != len(option_values):
            return False
        
        return True
    
    def _improve_question_quality(self, question: Dict[str, Any], difficulty: str) -> Dict[str, Any]:
        """Improve question quality based on difficulty level."""
        improved = question.copy()
        
        # Ensure question ends with question mark
        if not improved['question'].endswith('?'):
            improved['question'] += '?'
        
        # Improve option formatting
        for key, value in improved['options'].items():
            improved['options'][key] = value.strip()
        
        # Add explanation if missing
        if not improved.get('explanation'):
            improved['explanation'] = f"The correct answer is {improved['correct_answer']}."
        
        # Adjust difficulty-specific characteristics
        if difficulty == "beginner":
            # Ensure simple language
            improved['question'] = self._simplify_language(improved['question'])
        elif difficulty == "advanced":
            # Ensure complex, analytical questions
            improved['question'] = self._enhance_complexity(improved['question'])
        
        return improved
    
    def _simplify_language(self, text: str) -> str:
        """Simplify language for beginner questions."""
        # Basic simplification - in production, use more sophisticated NLP
        simple_replacements = {
            "utilize": "use",
            "facilitate": "help",
            "implement": "put into practice",
            "comprehensive": "complete",
            "substantial": "large"
        }
        
        for complex_word, simple_word in simple_replacements.items():
            text = text.replace(complex_word, simple_word)
        
        return text
    
    def _enhance_complexity(self, text: str) -> str:
        """Enhance complexity for advanced questions."""
        # Add analytical language
        if "what" in text.lower() and "?" in text:
            text = text.replace("What", "How would you analyze")
        
        return text
    
    def _calculate_quality_score(self, question: Dict[str, Any], difficulty: str) -> float:
        """Calculate quality score for a question."""
        score = 0.0
        
        # Question length (optimal range)
        question_length = len(question['question'].split())
        if 8 <= question_length <= 25:
            score += 0.2
        elif 5 <= question_length <= 30:
            score += 0.1
        
        # Option length balance
        option_lengths = [len(opt.split()) for opt in question['options'].values()]
        if max(option_lengths) - min(option_lengths) <= 5:
            score += 0.2
        
        # Readability score
        try:
            readability = textstat.flesch_reading_ease(question['question'])
            if 60 <= readability <= 80:
                score += 0.2
            elif 40 <= readability <= 90:
                score += 0.1
        except:
            pass
        
        # Explanation quality
        if question.get('explanation') and len(question['explanation'].split()) >= 5:
            score += 0.2
        
        # Difficulty appropriateness
        if difficulty == "beginner" and textstat.flesch_reading_ease(question['question']) > 70:
            score += 0.1
        elif difficulty == "advanced" and textstat.flesch_reading_ease(question['question']) < 50:
            score += 0.1
        
        # Question clarity (basic check)
        if "?" in question['question'] and len(question['question']) > 20:
            score += 0.1
        
        return min(score, 1.0)  # Cap at 1.0
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current AI model."""
        return {
            "model": self.model.value,
            "model_type": "openai" if self.model in [AIModel.OPENAI_GPT35, AIModel.OPENAI_GPT4] else "huggingface",
            "supports_streaming": self.model in [AIModel.OPENAI_GPT35, AIModel.OPENAI_GPT4],
            "max_tokens": 2000 if self.model in [AIModel.OPENAI_GPT35, AIModel.OPENAI_GPT4] else 1000,
            "device": "cuda" if torch.cuda.is_available() else "cpu"
        }
