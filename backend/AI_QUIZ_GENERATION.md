# AI-Powered Quiz Generation System

## Overview

The A1Score AI Quiz Generation System automatically creates high-quality multiple choice questions from document content using advanced AI models. It supports multiple difficulty levels, topic-focused generation, and comprehensive quality validation.

## Features

- **🤖 AI-Powered Generation**: Uses OpenAI GPT models for intelligent question creation
- **📊 Multiple Difficulty Levels**: Beginner, Intermediate, and Advanced question generation
- **🎯 Topic-Focused**: Generate questions focused on specific topics or concepts
- **✅ Quality Validation**: Automatic validation and quality scoring of generated questions
- **📈 Progress Tracking**: Real-time status updates during generation
- **🔍 Content Analysis**: Intelligent content analysis for optimal question generation
- **💾 Database Storage**: Persistent storage of generated quizzes with metadata

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Document      │    │   AI Service     │    │   Quiz          │
│   Content       │───▶│   (OpenAI/HF)    │───▶│   Generation    │
│   Analysis      │    │                  │    │   Service       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Quality       │◀───│   Question       │◀───│   Validation    │
│   Assessment    │    │   Validation     │    │   & Improvement │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Components

### 1. AI Service (`AIQuizGenerator`)

**Supported Models:**
- **OpenAI GPT-3.5 Turbo**: Fast, cost-effective, good quality
- **OpenAI GPT-4**: Highest quality, more expensive
- **Hugging Face FLAN-T5**: Open-source alternative
- **Hugging Face BLOOM**: Large language model option

**Features:**
- Intelligent prompt engineering for different difficulty levels
- Content preprocessing and optimization
- Response parsing and validation
- Quality scoring and improvement

### 2. Quiz Generation Service (`QuizGenerationService`)

**Capabilities:**
- Generate quizzes from documents or direct content
- Topic-focused question generation
- Progress tracking and status updates
- Error handling and recovery
- User-based access control

### 3. Question Validation System

**Validation Criteria:**
- **Content Relevance**: Questions must be relevant to source material
- **Clarity**: Questions must be clear and unambiguous
- **Answer Validity**: Only one correct answer per question
- **Distractor Quality**: Incorrect options must be plausible
- **Difficulty Appropriateness**: Questions match requested difficulty level

**Quality Metrics:**
- **Readability Score**: Flesch Reading Ease assessment
- **Question Length**: Optimal word count (8-25 words)
- **Option Balance**: Balanced length of answer options
- **Explanation Quality**: Comprehensive explanations provided

## API Endpoints

### Quiz Generation

#### `POST /api/quiz-generation/generate-from-document/{document_id}`
Generate a quiz from a specific document.

**Parameters:**
- `document_id`: ID of the document to generate quiz from
- `difficulty`: Difficulty level (beginner, intermediate, advanced)
- `num_questions`: Number of questions to generate (1-20)
- `topics`: Optional list of topics to focus on
- `title`: Optional custom title for the quiz

**Response:**
```json
{
  "success": true,
  "quiz_id": 123,
  "num_questions": 5,
  "generation_time": 12.5,
  "quality_score": 0.85
}
```

#### `POST /api/quiz-generation/generate-from-content`
Generate a quiz from provided text content.

**Request:**
```json
{
  "content": "Machine learning is a subset of artificial intelligence...",
  "difficulty": "intermediate",
  "num_questions": 5,
  "topics": ["neural networks", "algorithms"],
  "title": "ML Fundamentals Quiz"
}
```

### Quiz Management

#### `GET /api/quiz-generation/status/{quiz_id}`
Get the generation status of a quiz.

**Response:**
```json
{
  "quiz_id": 123,
  "status": "completed",
  "is_ai_generated": true,
  "generation_model": "gpt-3.5-turbo",
  "generation_time": 12.5,
  "quality_score": 0.85,
  "num_questions": 5
}
```

#### `GET /api/quiz-generation/my-quizzes`
Get all quizzes for the current user.

#### `DELETE /api/quiz-generation/{quiz_id}`
Delete a quiz.

### Statistics and Monitoring

#### `GET /api/quiz-generation/statistics`
Get quiz generation statistics.

**Response:**
```json
{
  "total_quizzes": 25,
  "ai_generated_quizzes": 20,
  "average_quality_score": 0.82,
  "difficulty_distribution": {
    "beginner": 5,
    "intermediate": 12,
    "advanced": 8
  },
  "generation_success_rate": 0.95,
  "model_info": {
    "model": "gpt-3.5-turbo",
    "model_type": "openai",
    "max_tokens": 2000
  }
}
```

#### `GET /api/quiz-generation/health`
Health check for the quiz generation service.

## Difficulty Levels

### Beginner
- **Focus**: Basic understanding and recall
- **Question Types**: Definition, identification, simple application
- **Language**: Simple, straightforward language
- **Readability**: High (70+ Flesch score)
- **Example**: "What is machine learning?"

### Intermediate
- **Focus**: Analysis and application of concepts
- **Question Types**: Comparison, analysis, problem-solving
- **Language**: Moderate complexity
- **Readability**: Medium (50-70 Flesch score)
- **Example**: "How does supervised learning differ from unsupervised learning?"

### Advanced
- **Focus**: Synthesis, evaluation, and critical thinking
- **Question Types**: Complex analysis, evaluation, synthesis
- **Language**: Sophisticated terminology
- **Readability**: Lower (30-50 Flesch score)
- **Example**: "Evaluate the trade-offs between different neural network architectures for image classification tasks."

## Question Quality Assessment

### Quality Score Calculation

The system calculates a quality score (0-1) based on multiple factors:

1. **Question Length** (20%): Optimal range of 8-25 words
2. **Option Balance** (20%): Balanced length of answer options
3. **Readability** (20%): Appropriate reading level for difficulty
4. **Explanation Quality** (20%): Comprehensive explanations provided
5. **Difficulty Appropriateness** (10%): Matches requested difficulty level
6. **Question Clarity** (10%): Clear, unambiguous questions

### Quality Categories

- **Excellent** (0.9-1.0): High-quality questions with clear explanations
- **Good** (0.7-0.89): Well-formed questions with minor improvements possible
- **Fair** (0.5-0.69): Acceptable questions but could be improved
- **Poor** (<0.5): Questions that need significant improvement

## Configuration

### Environment Variables

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Model Selection
DEFAULT_AI_MODEL=gpt-3.5-turbo

# Generation Settings
DEFAULT_NUM_QUESTIONS=5
MAX_QUESTIONS_PER_QUIZ=20
DEFAULT_QUALITY_THRESHOLD=0.7

# Content Processing
MAX_CONTENT_LENGTH=3000
MIN_CONTENT_LENGTH=100
```

### Model Configuration

```python
# OpenAI Models
AIQuizGenerator(openai_api_key, AIModel.OPENAI_GPT35)  # Fast, cost-effective
AIQuizGenerator(openai_api_key, AIModel.OPENAI_GPT4)   # Highest quality

# Hugging Face Models
AIQuizGenerator(None, AIModel.HUGGINGFACE_FLAN)        # Open-source
AIQuizGenerator(None, AIModel.HUGGINGFACE_BLOOM)       # Large model
```

## Usage Examples

### 1. Generate Quiz from Document

```python
import requests

# Generate quiz from document
response = requests.post(
    'http://localhost:8000/api/quiz-generation/generate-from-document/123',
    params={
        'difficulty': 'intermediate',
        'num_questions': 5,
        'topics': ['machine learning', 'algorithms']
    },
    headers={'Authorization': 'Bearer your_jwt_token'}
)

result = response.json()
print(f"Generated quiz {result['quiz_id']} with {result['num_questions']} questions")
```

### 2. Generate Quiz from Content

```python
content = """
Machine learning is a subset of artificial intelligence that focuses on algorithms 
that can learn from data. There are three main types: supervised learning, 
unsupervised learning, and reinforcement learning.
"""

response = requests.post(
    'http://localhost:8000/api/quiz-generation/generate-from-content',
    json={
        'content': content,
        'difficulty': 'beginner',
        'num_questions': 3,
        'title': 'ML Basics Quiz'
    },
    headers={'Authorization': 'Bearer your_jwt_token'}
)
```

### 3. Check Generation Status

```python
response = requests.get(
    'http://localhost:8000/api/quiz-generation/status/123',
    headers={'Authorization': 'Bearer your_jwt_token'}
)

status = response.json()
if status['status'] == 'completed':
    print(f"Quiz ready! Quality score: {status['quality_score']}")
```

## Error Handling

### Common Errors

1. **OpenAI API Key Missing**
   - Error: "AI quiz generation service is not configured"
   - Solution: Set OPENAI_API_KEY environment variable

2. **Insufficient Content**
   - Error: "No content available for quiz generation"
   - Solution: Ensure document has sufficient content or provide longer text

3. **Generation Failure**
   - Error: "No questions were generated"
   - Solution: Check content quality and try different parameters

4. **Rate Limiting**
   - Error: OpenAI API rate limit exceeded
   - Solution: Implement retry logic with exponential backoff

### Error Recovery

The system includes comprehensive error handling:

- **Automatic Retries**: For transient API failures
- **Fallback Models**: Switch to alternative models if primary fails
- **Partial Generation**: Return successfully generated questions even if some fail
- **Status Tracking**: Detailed error messages in generation status

## Performance Optimization

### 1. Content Preprocessing
- Remove excessive whitespace and formatting
- Filter out very short sentences
- Limit content length to avoid token limits
- Focus on relevant sections when topics are specified

### 2. Batch Processing
- Generate multiple questions in single API call
- Optimize prompts for batch generation
- Reduce API calls and costs

### 3. Caching
- Cache generated questions for similar content
- Store model responses for reuse
- Implement intelligent content hashing

### 4. Quality Filtering
- Pre-filter low-quality content
- Skip generation for unsuitable material
- Implement content suitability scoring

## Security Considerations

1. **API Key Protection**: Secure storage of OpenAI API keys
2. **Content Sanitization**: Clean and validate all input content
3. **User Isolation**: Users can only access their own quizzes
4. **Rate Limiting**: Prevent abuse of generation endpoints
5. **Input Validation**: Strict validation of all parameters

## Monitoring and Analytics

### Metrics Tracked

- **Generation Success Rate**: Percentage of successful generations
- **Average Quality Score**: Mean quality across all generated questions
- **Generation Time**: Time taken for quiz generation
- **Model Usage**: Which models are used most frequently
- **Difficulty Distribution**: Breakdown of generated quiz difficulties
- **Error Rates**: Frequency and types of generation errors

### Logging

- **Generation Requests**: All quiz generation attempts
- **API Calls**: OpenAI API usage and responses
- **Quality Scores**: Detailed quality assessments
- **Error Tracking**: Comprehensive error logging
- **Performance Metrics**: Generation times and resource usage

## Future Enhancements

1. **Multi-language Support**: Generate questions in different languages
2. **Question Types**: Support for fill-in-the-blank, true/false, etc.
3. **Adaptive Difficulty**: Automatically adjust difficulty based on user performance
4. **Content Enhancement**: Improve content before generation
5. **Collaborative Generation**: Allow multiple users to contribute to quiz creation
6. **Real-time Generation**: WebSocket-based real-time status updates
7. **Advanced Analytics**: Detailed insights into quiz performance and effectiveness
