import logging
import re
import time
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
import openai
import textstat
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
import spacy
from textblob import TextBlob

logger = logging.getLogger(__name__)

class FeynmanStep(Enum):
    CHOOSE_CONCEPT = "choose_concept"
    EXPLAIN_SIMPLY = "explain_simply"
    IDENTIFY_GAPS = "identify_gaps"
    USE_ANALOGIES = "use_analogies"
    CREATE_EXAMPLES = "create_examples"
    REFINE_EXPLANATION = "refine_explanation"

class FeynmanExplainer:
    """Service for explaining complex content using the Feynman Technique."""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Initialize the Feynman explainer.
        
        Args:
            openai_api_key: OpenAI API key for AI-powered explanations
        """
        self.openai_client = None
        self.nlp = None
        
        if openai_api_key:
            openai.api_key = openai_api_key
            self.openai_client = openai.OpenAI(api_key=openai_api_key)
        
        # Initialize spaCy for text processing
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy English model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
    
    def explain_content(
        self, 
        content: str, 
        complexity_level: str = "intermediate",
        target_audience: str = "general",
        use_ai: bool = True
    ) -> Dict[str, Any]:
        """
        Explain complex content using the Feynman Technique.
        
        Args:
            content: Complex content to explain
            complexity_level: Target complexity level (beginner, intermediate, advanced)
            target_audience: Target audience (general, student, professional)
            use_ai: Whether to use AI for enhanced explanations
            
        Returns:
            Dictionary with explanation components
        """
        try:
            start_time = time.time()
            
            # Step 1: Analyze the content
            content_analysis = self._analyze_content(content)
            
            # Step 2: Identify key concepts
            key_concepts = self._identify_key_concepts(content, content_analysis)
            
            # Step 3: Apply Feynman Technique
            feynman_explanation = self._apply_feynman_technique(
                content, key_concepts, complexity_level, target_audience, use_ai
            )
            
            # Step 4: Generate analogies and examples
            analogies = self._generate_analogies(key_concepts, complexity_level, use_ai)
            examples = self._generate_examples(key_concepts, complexity_level, use_ai)
            
            # Step 5: Create step-by-step breakdown
            step_by_step = self._create_step_by_step_breakdown(
                feynman_explanation, key_concepts, complexity_level
            )
            
            # Step 6: Calculate quality metrics
            quality_metrics = self._calculate_quality_metrics(
                content, feynman_explanation, complexity_level
            )
            
            generation_time = time.time() - start_time
            
            return {
                "simplified_explanation": feynman_explanation,
                "key_concepts": key_concepts,
                "analogies": analogies,
                "examples": examples,
                "step_by_step_breakdown": step_by_step,
                "quality_metrics": quality_metrics,
                "generation_time": generation_time,
                "complexity_level": complexity_level,
                "target_audience": target_audience
            }
            
        except Exception as e:
            logger.error(f"Error explaining content: {e}")
            raise
    
    def _analyze_content(self, content: str) -> Dict[str, Any]:
        """Analyze the complexity and structure of the content."""
        try:
            # Basic text analysis
            sentences = sent_tokenize(content)
            words = word_tokenize(content)
            
            # Remove stopwords for analysis
            stop_words = set(stopwords.words('english'))
            filtered_words = [word.lower() for word in words if word.lower() not in stop_words and word.isalpha()]
            
            # Calculate readability
            readability_score = textstat.flesch_reading_ease(content)
            
            # Calculate complexity metrics
            avg_sentence_length = len(words) / len(sentences) if sentences else 0
            avg_word_length = sum(len(word) for word in words) / len(words) if words else 0
            
            # Identify technical terms
            technical_terms = self._identify_technical_terms(content)
            
            # Sentiment analysis
            sentiment = TextBlob(content).sentiment
            
            return {
                "readability_score": readability_score,
                "avg_sentence_length": avg_sentence_length,
                "avg_word_length": avg_word_length,
                "technical_terms": technical_terms,
                "sentiment": {
                    "polarity": sentiment.polarity,
                    "subjectivity": sentiment.subjectivity
                },
                "word_count": len(words),
                "sentence_count": len(sentences)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing content: {e}")
            return {}
    
    def _identify_technical_terms(self, content: str) -> List[str]:
        """Identify technical terms in the content."""
        try:
            if not self.nlp:
                # Fallback: simple pattern matching
                technical_patterns = [
                    r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b',  # Capitalized terms
                    r'\b\w+[-_]\w+\b',  # Hyphenated or underscored terms
                    r'\b\w+ing\b',  # Technical processes
                    r'\b\w+tion\b',  # Technical concepts
                ]
                
                technical_terms = []
                for pattern in technical_patterns:
                    matches = re.findall(pattern, content)
                    technical_terms.extend(matches)
                
                return list(set(technical_terms))
            
            # Use spaCy for more sophisticated analysis
            doc = self.nlp(content)
            technical_terms = []
            
            for token in doc:
                # Identify potential technical terms
                if (token.pos_ in ['NOUN', 'PROPN'] and 
                    len(token.text) > 3 and 
                    not token.is_stop and
                    token.text.isalpha()):
                    technical_terms.append(token.text)
            
            return list(set(technical_terms))
            
        except Exception as e:
            logger.error(f"Error identifying technical terms: {e}")
            return []
    
    def _identify_key_concepts(self, content: str, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify key concepts in the content."""
        try:
            key_concepts = []
            
            # Extract concepts from technical terms
            technical_terms = analysis.get("technical_terms", [])
            
            for term in technical_terms[:10]:  # Limit to top 10 terms
                # Find context around the term
                context = self._find_term_context(content, term)
                
                concept = {
                    "term": term,
                    "context": context,
                    "importance": self._calculate_concept_importance(term, content),
                    "definition": self._get_concept_definition(term, context)
                }
                key_concepts.append(concept)
            
            # Sort by importance
            key_concepts.sort(key=lambda x: x["importance"], reverse=True)
            
            return key_concepts[:5]  # Return top 5 concepts
            
        except Exception as e:
            logger.error(f"Error identifying key concepts: {e}")
            return []
    
    def _find_term_context(self, content: str, term: str) -> str:
        """Find context around a technical term."""
        try:
            # Find the term in the content
            pattern = re.compile(rf'\b{re.escape(term)}\b', re.IGNORECASE)
            match = pattern.search(content)
            
            if match:
                start = max(0, match.start() - 100)
                end = min(len(content), match.end() + 100)
                context = content[start:end].strip()
                return context
            
            return ""
            
        except Exception as e:
            logger.error(f"Error finding term context: {e}")
            return ""
    
    def _calculate_concept_importance(self, term: str, content: str) -> float:
        """Calculate the importance of a concept based on frequency and context."""
        try:
            # Count frequency
            frequency = len(re.findall(rf'\b{re.escape(term)}\b', content, re.IGNORECASE))
            
            # Check if it appears in important positions (beginning of sentences, etc.)
            important_positions = 0
            sentences = sent_tokenize(content)
            for sentence in sentences:
                if sentence.strip().lower().startswith(term.lower()):
                    important_positions += 1
            
            # Calculate importance score
            importance = frequency + (important_positions * 2)
            return importance
            
        except Exception as e:
            logger.error(f"Error calculating concept importance: {e}")
            return 0.0
    
    def _get_concept_definition(self, term: str, context: str) -> str:
        """Get a simple definition of a concept."""
        try:
            # Simple pattern-based definition extraction
            definition_patterns = [
                rf'{re.escape(term)}\s+is\s+([^.]*)',
                rf'{re.escape(term)}\s+refers\s+to\s+([^.]*)',
                rf'{re.escape(term)}\s+means\s+([^.]*)',
                rf'define[^.]*{re.escape(term)}[^.]*as\s+([^.]*)',
            ]
            
            for pattern in definition_patterns:
                match = re.search(pattern, context, re.IGNORECASE)
                if match:
                    definition = match.group(1).strip()
                    if len(definition) > 10:  # Ensure it's substantial
                        return definition
            
            return f"A concept related to {term}"
            
        except Exception as e:
            logger.error(f"Error getting concept definition: {e}")
            return f"A concept related to {term}"
    
    def _apply_feynman_technique(
        self, 
        content: str, 
        key_concepts: List[Dict[str, Any]], 
        complexity_level: str,
        target_audience: str,
        use_ai: bool
    ) -> str:
        """Apply the Feynman Technique to simplify the content."""
        try:
            if use_ai and self.openai_client:
                return self._ai_feynman_explanation(content, key_concepts, complexity_level, target_audience)
            else:
                return self._rule_based_feynman_explanation(content, key_concepts, complexity_level)
                
        except Exception as e:
            logger.error(f"Error applying Feynman technique: {e}")
            return content  # Return original content as fallback
    
    def _ai_feynman_explanation(
        self, 
        content: str, 
        key_concepts: List[Dict[str, Any]], 
        complexity_level: str,
        target_audience: str
    ) -> str:
        """Use AI to generate Feynman-style explanations."""
        try:
            concepts_text = "\n".join([f"- {concept['term']}: {concept['definition']}" for concept in key_concepts])
            
            prompt = f"""
            Explain the following complex content using the Feynman Technique. 
            Break it down into simple, clear language that a {target_audience} can understand.
            
            Target complexity level: {complexity_level}
            
            Key concepts to focus on:
            {concepts_text}
            
            Original content:
            {content}
            
            Please provide a simplified explanation that:
            1. Uses simple, everyday language
            2. Avoids jargon and technical terms where possible
            3. Explains concepts step by step
            4. Uses analogies and examples
            5. Builds understanding progressively
            
            Keep the explanation clear and engaging.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert teacher who excels at explaining complex concepts in simple terms using the Feynman Technique."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating AI Feynman explanation: {e}")
            return self._rule_based_feynman_explanation(content, key_concepts, complexity_level)
    
    def _rule_based_feynman_explanation(
        self, 
        content: str, 
        key_concepts: List[Dict[str, Any]], 
        complexity_level: str
    ) -> str:
        """Generate Feynman-style explanations using rule-based approach."""
        try:
            # Start with the original content
            explanation = content
            
            # Replace technical terms with simpler explanations
            for concept in key_concepts:
                term = concept['term']
                definition = concept['definition']
                
                # Create a simpler explanation
                simple_explanation = f"{term} (which means {definition})"
                
                # Replace first occurrence with explanation
                explanation = explanation.replace(term, simple_explanation, 1)
            
            # Break down long sentences
            explanation = self._break_down_long_sentences(explanation)
            
            # Add connecting phrases for clarity
            explanation = self._add_connecting_phrases(explanation)
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error generating rule-based Feynman explanation: {e}")
            return content
    
    def _break_down_long_sentences(self, text: str) -> str:
        """Break down long sentences into shorter, clearer ones."""
        try:
            sentences = sent_tokenize(text)
            simplified_sentences = []
            
            for sentence in sentences:
                if len(sentence.split()) > 25:  # Long sentence
                    # Try to break it down
                    parts = sentence.split(',')
                    if len(parts) > 1:
                        simplified_sentences.extend([part.strip() for part in parts])
                    else:
                        simplified_sentences.append(sentence)
                else:
                    simplified_sentences.append(sentence)
            
            return ' '.join(simplified_sentences)
            
        except Exception as e:
            logger.error(f"Error breaking down sentences: {e}")
            return text
    
    def _add_connecting_phrases(self, text: str) -> str:
        """Add connecting phrases to improve flow."""
        try:
            # Add connecting phrases between sentences
            connecting_phrases = [
                "In other words,",
                "To put it simply,",
                "What this means is,",
                "Essentially,",
                "In simple terms,"
            ]
            
            sentences = sent_tokenize(text)
            if len(sentences) > 1:
                # Add connecting phrase to second sentence
                sentences[1] = f"{connecting_phrases[0]} {sentences[1].lower()}"
            
            return ' '.join(sentences)
            
        except Exception as e:
            logger.error(f"Error adding connecting phrases: {e}")
            return text
    
    def _generate_analogies(self, key_concepts: List[Dict[str, Any]], complexity_level: str, use_ai: bool) -> List[Dict[str, Any]]:
        """Generate analogies for key concepts."""
        try:
            analogies = []
            
            for concept in key_concepts[:3]:  # Generate analogies for top 3 concepts
                if use_ai and self.openai_client:
                    analogy = self._ai_generate_analogy(concept, complexity_level)
                else:
                    analogy = self._rule_based_analogy(concept)
                
                if analogy:
                    analogies.append(analogy)
            
            return analogies
            
        except Exception as e:
            logger.error(f"Error generating analogies: {e}")
            return []
    
    def _ai_generate_analogy(self, concept: Dict[str, Any], complexity_level: str) -> Optional[Dict[str, Any]]:
        """Use AI to generate analogies."""
        try:
            prompt = f"""
            Create a simple analogy to explain the concept "{concept['term']}" 
            which means "{concept['definition']}".
            
            Target complexity level: {complexity_level}
            
            Please provide:
            1. A simple analogy using everyday objects or situations
            2. An explanation of how the analogy relates to the concept
            3. Why this analogy helps understand the concept
            
            Make it relatable and easy to understand.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert at creating simple, relatable analogies for complex concepts."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.8
            )
            
            analogy_text = response.choices[0].message.content.strip()
            
            return {
                "concept": concept['term'],
                "analogy": analogy_text,
                "type": "ai_generated"
            }
            
        except Exception as e:
            logger.error(f"Error generating AI analogy: {e}")
            return None
    
    def _rule_based_analogy(self, concept: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate analogies using rule-based approach."""
        try:
            term = concept['term'].lower()
            definition = concept['definition'].lower()
            
            # Simple analogy patterns
            analogies = {
                'learning': 'Learning is like building a house - you need a strong foundation first.',
                'process': 'A process is like following a recipe - you do steps in order to get a result.',
                'system': 'A system is like a team - different parts work together for a common goal.',
                'method': 'A method is like a tool - you use it to accomplish a specific task.',
                'approach': 'An approach is like choosing a path - there are different ways to reach your destination.'
            }
            
            # Find matching analogy
            for key, analogy in analogies.items():
                if key in term or key in definition:
                    return {
                        "concept": concept['term'],
                        "analogy": analogy,
                        "type": "rule_based"
                    }
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating rule-based analogy: {e}")
            return None
    
    def _generate_examples(self, key_concepts: List[Dict[str, Any]], complexity_level: str, use_ai: bool) -> List[Dict[str, Any]]:
        """Generate examples for key concepts."""
        try:
            examples = []
            
            for concept in key_concepts[:3]:  # Generate examples for top 3 concepts
                if use_ai and self.openai_client:
                    example = self._ai_generate_example(concept, complexity_level)
                else:
                    example = self._rule_based_example(concept)
                
                if example:
                    examples.append(example)
            
            return examples
            
        except Exception as e:
            logger.error(f"Error generating examples: {e}")
            return []
    
    def _ai_generate_example(self, concept: Dict[str, Any], complexity_level: str) -> Optional[Dict[str, Any]]:
        """Use AI to generate examples."""
        try:
            prompt = f"""
            Create a concrete, real-world example to illustrate the concept "{concept['term']}" 
            which means "{concept['definition']}".
            
            Target complexity level: {complexity_level}
            
            Please provide:
            1. A specific, concrete example
            2. An explanation of how the example demonstrates the concept
            3. Why this example is helpful for understanding
            
            Make it practical and relatable.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert at creating clear, practical examples for complex concepts."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.8
            )
            
            example_text = response.choices[0].message.content.strip()
            
            return {
                "concept": concept['term'],
                "example": example_text,
                "type": "ai_generated"
            }
            
        except Exception as e:
            logger.error(f"Error generating AI example: {e}")
            return None
    
    def _rule_based_example(self, concept: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate examples using rule-based approach."""
        try:
            term = concept['term'].lower()
            definition = concept['definition'].lower()
            
            # Simple example patterns
            examples = {
                'learning': 'For example, when you learn to ride a bike, you start with training wheels, then practice balance, and finally ride without help.',
                'process': 'For example, making coffee is a process: you grind beans, add water, heat it, and filter it.',
                'system': 'For example, a car is a system with an engine, wheels, brakes, and steering that all work together.',
                'method': 'For example, the scientific method involves observing, forming hypotheses, testing, and drawing conclusions.',
                'approach': 'For example, when solving a math problem, you can use algebra, geometry, or calculus - different approaches for the same goal.'
            }
            
            # Find matching example
            for key, example in examples.items():
                if key in term or key in definition:
                    return {
                        "concept": concept['term'],
                        "example": example,
                        "type": "rule_based"
                    }
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating rule-based example: {e}")
            return None
    
    def _create_step_by_step_breakdown(
        self, 
        explanation: str, 
        key_concepts: List[Dict[str, Any]], 
        complexity_level: str
    ) -> List[Dict[str, Any]]:
        """Create a step-by-step learning breakdown."""
        try:
            steps = []
            
            # Step 1: Introduction
            steps.append({
                "step_number": 1,
                "title": "Introduction",
                "content": "Let's start by understanding what we're learning about.",
                "concepts": [concept['term'] for concept in key_concepts[:2]],
                "estimated_time": 2
            })
            
            # Step 2: Key Concepts
            for i, concept in enumerate(key_concepts[:3], 2):
                steps.append({
                    "step_number": i,
                    "title": f"Understanding {concept['term']}",
                    "content": concept['definition'],
                    "concepts": [concept['term']],
                    "estimated_time": 3
                })
            
            # Step 3: Putting it together
            steps.append({
                "step_number": len(steps) + 1,
                "title": "Putting it all together",
                "content": "Now let's see how these concepts work together.",
                "concepts": [concept['term'] for concept in key_concepts],
                "estimated_time": 5
            })
            
            # Step 4: Practice
            steps.append({
                "step_number": len(steps) + 1,
                "title": "Practice and application",
                "content": "Try to apply what you've learned to new situations.",
                "concepts": [],
                "estimated_time": 10
            })
            
            return steps
            
        except Exception as e:
            logger.error(f"Error creating step-by-step breakdown: {e}")
            return []
    
    def _calculate_quality_metrics(
        self, 
        original_content: str, 
        explanation: str, 
        complexity_level: str
    ) -> Dict[str, Any]:
        """Calculate quality metrics for the explanation."""
        try:
            # Readability improvement
            original_readability = textstat.flesch_reading_ease(original_content)
            explanation_readability = textstat.flesch_reading_ease(explanation)
            readability_improvement = explanation_readability - original_readability
            
            # Length reduction
            original_length = len(original_content.split())
            explanation_length = len(explanation.split())
            length_reduction = (original_length - explanation_length) / original_length if original_length > 0 else 0
            
            # Complexity reduction (based on sentence length)
            original_sentences = sent_tokenize(original_content)
            explanation_sentences = sent_tokenize(explanation)
            
            original_avg_sentence_length = sum(len(s.split()) for s in original_sentences) / len(original_sentences) if original_sentences else 0
            explanation_avg_sentence_length = sum(len(s.split()) for s in explanation_sentences) / len(explanation_sentences) if explanation_sentences else 0
            
            complexity_reduction = (original_avg_sentence_length - explanation_avg_sentence_length) / original_avg_sentence_length if original_avg_sentence_length > 0 else 0
            
            return {
                "original_readability": original_readability,
                "explanation_readability": explanation_readability,
                "readability_improvement": readability_improvement,
                "length_reduction": length_reduction,
                "complexity_reduction": complexity_reduction,
                "explanation_length": explanation_length,
                "original_length": original_length
            }
            
        except Exception as e:
            logger.error(f"Error calculating quality metrics: {e}")
            return {}
