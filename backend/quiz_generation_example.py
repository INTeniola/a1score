#!/usr/bin/env python3
"""
AI Quiz Generation System Usage Example for A1Score application.
This script demonstrates how to use the AI quiz generation system.
"""

import requests
import json
import time
from typing import Dict, Any

# Configuration
API_BASE_URL = "http://localhost:8000"
JWT_TOKEN = "your_jwt_token_here"  # Replace with actual token

class QuizGenerationClient:
    """Client for interacting with the AI Quiz Generation API."""
    
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    def generate_quiz_from_document(
        self, 
        document_id: int, 
        difficulty: str = "intermediate",
        num_questions: int = 5,
        topics: list = None,
        title: str = None
    ) -> Dict[str, Any]:
        """Generate a quiz from a document."""
        url = f"{self.base_url}/api/quiz-generation/generate-from-document/{document_id}"
        params = {
            "difficulty": difficulty,
            "num_questions": num_questions
        }
        
        if topics:
            params["topics"] = topics
        if title:
            params["title"] = title
        
        response = requests.post(url, params=params, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def generate_quiz_from_content(
        self,
        content: str,
        difficulty: str = "intermediate",
        num_questions: int = 5,
        topics: list = None,
        title: str = "Generated Quiz"
    ) -> Dict[str, Any]:
        """Generate a quiz from content."""
        url = f"{self.base_url}/api/quiz-generation/generate-from-content"
        data = {
            "content": content,
            "difficulty": difficulty,
            "num_questions": num_questions,
            "title": title
        }
        
        if topics:
            data["topics"] = topics
        
        response = requests.post(url, json=data, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_quiz_status(self, quiz_id: int) -> Dict[str, Any]:
        """Get quiz generation status."""
        url = f"{self.base_url}/api/quiz-generation/status/{quiz_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_my_quizzes(self, limit: int = 50, offset: int = 0) -> list:
        """Get all quizzes for the current user."""
        url = f"{self.base_url}/api/quiz-generation/my-quizzes"
        params = {"limit": limit, "offset": offset}
        response = requests.get(url, params=params, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_quiz_statistics(self) -> Dict[str, Any]:
        """Get quiz generation statistics."""
        url = f"{self.base_url}/api/quiz-generation/statistics"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> Dict[str, Any]:
        """Check quiz generation service health."""
        url = f"{self.base_url}/api/quiz-generation/health"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

def demonstrate_quiz_generation():
    """Demonstrate the AI quiz generation system."""
    print("🤖 AI Quiz Generation System Demonstration")
    print("=" * 60)
    
    # Initialize client
    client = QuizGenerationClient(API_BASE_URL, JWT_TOKEN)
    
    # Check service health
    print("\n1. Health Check")
    try:
        health = client.health_check()
        print(f"✅ Service Status: {health['status']}")
        print(f"   Model: {health.get('model_info', {}).get('model', 'unknown')}")
        print(f"   OpenAI Configured: {health.get('openai_configured', False)}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Example content for quiz generation
    sample_content = """
    Machine Learning Fundamentals
    
    Machine learning is a subset of artificial intelligence that focuses on algorithms 
    that can learn from data without being explicitly programmed. There are three main 
    types of machine learning:
    
    1. Supervised Learning: Uses labeled training data to learn a mapping from inputs 
       to outputs. Examples include linear regression, decision trees, and neural networks.
       The algorithm learns from examples where both input and desired output are known.
    
    2. Unsupervised Learning: Finds hidden patterns in data without labeled examples.
       Examples include clustering algorithms like K-means and dimensionality reduction 
       techniques like PCA. The algorithm must discover structure in the data on its own.
    
    3. Reinforcement Learning: Learns through interaction with an environment using 
       rewards and penalties. Examples include Q-learning and policy gradient methods.
       The algorithm learns to make decisions by trial and error.
    
    Key concepts in machine learning include:
    - Training and testing data: Data is split to train the model and evaluate performance
    - Overfitting and underfitting: Common problems in model training
    - Cross-validation: Technique to assess model generalization
    - Feature engineering: Process of creating relevant input features
    - Model evaluation metrics: Methods to measure model performance
    """
    
    # Generate quiz from content
    print("\n2. Generate Quiz from Content")
    try:
        print("📝 Generating quiz from sample content...")
        result = client.generate_quiz_from_content(
            content=sample_content,
            difficulty="intermediate",
            num_questions=3,
            topics=["supervised learning", "unsupervised learning"],
            title="Machine Learning Basics Quiz"
        )
        
        quiz_id = result['quiz_id']
        print(f"✅ Quiz generated successfully!")
        print(f"   Quiz ID: {quiz_id}")
        print(f"   Questions: {result['num_questions']}")
        print(f"   Generation Time: {result['generation_time']:.2f} seconds")
        print(f"   Quality Score: {result['quality_score']:.3f}")
        
        # Get detailed status
        status = client.get_quiz_status(quiz_id)
        print(f"   Status: {status['status']}")
        print(f"   Model Used: {status['generation_model']}")
        
    except Exception as e:
        print(f"❌ Error generating quiz: {e}")
        return
    
    # Generate quiz with different difficulty levels
    print("\n3. Generate Quizzes with Different Difficulty Levels")
    
    difficulties = ["beginner", "intermediate", "advanced"]
    quiz_ids = []
    
    for difficulty in difficulties:
        try:
            print(f"📊 Generating {difficulty} quiz...")
            result = client.generate_quiz_from_content(
                content=sample_content,
                difficulty=difficulty,
                num_questions=2,
                title=f"ML {difficulty.title()} Quiz"
            )
            
            quiz_ids.append(result['quiz_id'])
            print(f"   ✅ {difficulty.title()} quiz created (ID: {result['quiz_id']})")
            print(f"   Quality Score: {result['quality_score']:.3f}")
            
        except Exception as e:
            print(f"   ❌ Error generating {difficulty} quiz: {e}")
    
    # Get user's quizzes
    print("\n4. User's Quizzes")
    try:
        quizzes = client.get_my_quizzes(limit=10)
        print(f"📚 Found {len(quizzes)} quizzes")
        
        for quiz in quizzes[:5]:  # Show first 5
            print(f"   • {quiz['title']}")
            print(f"     ID: {quiz['id']}, Difficulty: {quiz['difficulty_level']}")
            print(f"     Questions: {quiz['num_questions']}, Quality: {quiz.get('quality_score', 'N/A')}")
            print(f"     AI Generated: {quiz['is_ai_generated']}")
            print()
            
    except Exception as e:
        print(f"❌ Error getting quizzes: {e}")
    
    # Get statistics
    print("\n5. Quiz Generation Statistics")
    try:
        stats = client.get_quiz_statistics()
        print(f"📈 Statistics:")
        print(f"   Total Quizzes: {stats['total_quizzes']}")
        print(f"   AI Generated: {stats['ai_generated_quizzes']}")
        print(f"   Average Quality: {stats['average_quality_score']:.3f}")
        print(f"   Success Rate: {stats['generation_success_rate']:.1%}")
        print(f"   Difficulty Distribution:")
        
        for difficulty, count in stats['difficulty_distribution'].items():
            print(f"     {difficulty.title()}: {count}")
        
        print(f"   Model Info:")
        model_info = stats['model_info']
        print(f"     Model: {model_info['model']}")
        print(f"     Type: {model_info['model_type']}")
        print(f"     Max Tokens: {model_info['max_tokens']}")
        
    except Exception as e:
        print(f"❌ Error getting statistics: {e}")
    
    # Demonstrate topic-focused generation
    print("\n6. Topic-Focused Quiz Generation")
    try:
        print("🎯 Generating topic-focused quiz...")
        result = client.generate_quiz_from_content(
            content=sample_content,
            difficulty="advanced",
            num_questions=2,
            topics=["reinforcement learning", "neural networks"],
            title="Advanced ML Topics Quiz"
        )
        
        print(f"✅ Topic-focused quiz created!")
        print(f"   Quiz ID: {result['quiz_id']}")
        print(f"   Quality Score: {result['quality_score']:.3f}")
        
    except Exception as e:
        print(f"❌ Error generating topic-focused quiz: {e}")
    
    print("\n🎉 AI Quiz Generation demonstration completed!")
    print("\nNext steps:")
    print("- Try generating quizzes from your own documents")
    print("- Experiment with different difficulty levels")
    print("- Use topic-focused generation for specific areas")
    print("- Check the API documentation at http://localhost:8000/docs")

def create_sample_quiz_content():
    """Create sample content for testing quiz generation."""
    content = """
    Data Science Process and Machine Learning
    
    Data science is an interdisciplinary field that combines statistics, programming, 
    and domain expertise to extract insights from data. The typical data science 
    process includes several key steps:
    
    1. Problem Definition: Clearly define the business problem and success metrics.
       This step is crucial as it guides all subsequent work.
    
    2. Data Collection: Gather relevant data from various sources including databases, 
       APIs, web scraping, and surveys. Data quality is essential for good results.
    
    3. Data Cleaning: Handle missing values, outliers, and inconsistencies in the data.
       This step often takes 60-80% of the total project time.
    
    4. Exploratory Data Analysis (EDA): Understand the data through visualization 
       and statistical analysis to identify patterns and relationships.
    
    5. Feature Engineering: Create new features or transform existing ones to improve 
       model performance. This is often where domain expertise is most valuable.
    
    6. Model Building: Apply appropriate machine learning algorithms to solve the problem.
       Common algorithms include linear regression, decision trees, and neural networks.
    
    7. Model Evaluation: Assess model performance using appropriate metrics and 
       validation techniques. Common metrics include accuracy, precision, recall, and F1-score.
    
    8. Deployment: Integrate the model into production systems for real-world use.
       This includes monitoring and maintaining the model over time.
    
    Popular tools in data science include Python (pandas, scikit-learn, matplotlib), 
    R, SQL, and various cloud platforms. The choice of tools depends on the specific 
    requirements of the project and the team's expertise.
    """
    
    return content

if __name__ == "__main__":
    # Check if JWT token is provided
    if JWT_TOKEN == "your_jwt_token_here":
        print("❌ Please update the JWT_TOKEN variable with a valid token")
        print("You can get a token by:")
        print("1. Registering a user: POST /api/auth/register")
        print("2. Logging in: POST /api/auth/login")
        print("3. Using the returned access_token")
        exit(1)
    
    demonstrate_quiz_generation()
