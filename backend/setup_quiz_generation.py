#!/usr/bin/env python3
"""
AI Quiz Generation System Setup Script for A1Score application.
This script helps set up the AI quiz generation system with proper configuration.
"""

import os
import sys
import asyncio
from pathlib import Path

# Add the app directory to the path
sys.path.append(os.path.dirname(__file__))

from app.core.database import engine, SessionLocal
from app.core.config import settings
from app.services.ai_service import AIQuizGenerator, AIModel
from app.services.quiz_generator import QuizGenerationService

def check_dependencies():
    """Check if all required dependencies are installed."""
    print("Checking AI Quiz Generation dependencies...")
    
    required_packages = [
        'openai',
        'transformers',
        'torch',
        'nltk',
        'spacy',
        'textstat'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"✗ {package} - MISSING")
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Install them with: pip install -r requirements.txt")
        return False
    
    print("All dependencies are installed!")
    return True

def check_openai_configuration():
    """Check OpenAI API configuration."""
    print("\nChecking OpenAI configuration...")
    
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        print("✗ OPENAI_API_KEY environment variable not set")
        print("Set it with: export OPENAI_API_KEY=your_api_key_here")
        return False
    
    # Test API key validity
    try:
        from app.services.ai_service import AIQuizGenerator
        ai_service = AIQuizGenerator(openai_api_key, AIModel.OPENAI_GPT35)
        
        # Test with a simple generation
        test_questions = ai_service.generate_quiz_questions(
            content="Machine learning is a subset of artificial intelligence.",
            difficulty="beginner",
            num_questions=1
        )
        
        if test_questions:
            print("✓ OpenAI API key is valid and working")
            print(f"  Test generation successful: {len(test_questions)} question(s)")
            return True
        else:
            print("✗ OpenAI API test generation failed")
            return False
            
    except Exception as e:
        print(f"✗ OpenAI API error: {e}")
        return False

def check_nltk_data():
    """Check if required NLTK data is available."""
    print("\nChecking NLTK data...")
    
    try:
        import nltk
        
        # Check for required NLTK data
        required_data = ['punkt', 'stopwords']
        
        for data_name in required_data:
            try:
                nltk.data.find(f'tokenizers/{data_name}' if data_name == 'punkt' else f'corpora/{data_name}')
                print(f"✓ NLTK {data_name} data available")
            except LookupError:
                print(f"✗ NLTK {data_name} data missing")
                print(f"  Download with: python -c \"import nltk; nltk.download('{data_name}')\"")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Error checking NLTK data: {e}")
        return False

def check_spacy_model():
    """Check if spaCy English model is available."""
    print("\nChecking spaCy model...")
    
    try:
        import spacy
        
        try:
            nlp = spacy.load("en_core_web_sm")
            print("✓ spaCy English model (en_core_web_sm) available")
            return True
        except OSError:
            print("✗ spaCy English model not found")
            print("Install with: python -m spacy download en_core_web_sm")
            return False
            
    except Exception as e:
        print(f"✗ Error checking spaCy model: {e}")
        return False

def test_ai_service():
    """Test the AI service functionality."""
    print("\nTesting AI service...")
    
    try:
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            print("✗ Cannot test AI service without OpenAI API key")
            return False
        
        ai_service = AIQuizGenerator(openai_api_key, AIModel.OPENAI_GPT35)
        
        # Test question generation
        test_content = """
        Machine learning is a subset of artificial intelligence that focuses on 
        algorithms that can learn from data. There are three main types: supervised 
        learning, unsupervised learning, and reinforcement learning.
        """
        
        questions = ai_service.generate_quiz_questions(
            content=test_content,
            difficulty="intermediate",
            num_questions=2
        )
        
        if questions:
            print(f"✓ AI service working")
            print(f"  Generated {len(questions)} questions")
            
            # Check question quality
            for i, question in enumerate(questions, 1):
                quality_score = question.get('quality_score', 0)
                print(f"  Question {i} quality score: {quality_score:.3f}")
            
            return True
        else:
            print("✗ AI service failed to generate questions")
            return False
            
    except Exception as e:
        print(f"✗ Error testing AI service: {e}")
        return False

def test_quiz_generation_service():
    """Test the quiz generation service."""
    print("\nTesting quiz generation service...")
    
    try:
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            print("✗ Cannot test quiz generation service without OpenAI API key")
            return False
        
        db = SessionLocal()
        quiz_service = QuizGenerationService(db, openai_api_key)
        
        # Test content generation
        test_content = """
        Data science is an interdisciplinary field that combines statistics, 
        programming, and domain expertise to extract insights from data.
        """
        
        # Note: This would normally be async, but we'll just test initialization
        print("✓ Quiz generation service initialized successfully")
        print(f"  Model info: {quiz_service.ai_generator.get_model_info()}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"✗ Error testing quiz generation service: {e}")
        return False

def run_database_migrations():
    """Run database migrations for the quiz generation system."""
    print("\nRunning database migrations...")
    
    try:
        import subprocess
        result = subprocess.run(
            ["alembic", "upgrade", "head"],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(__file__)
        )
        
        if result.returncode == 0:
            print("✓ Database migrations completed successfully")
            return True
        else:
            print(f"✗ Migration failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"✗ Error running migrations: {e}")
        return False

def create_environment_template():
    """Create environment template file."""
    print("\nCreating environment template...")
    
    env_template = """# AI Quiz Generation Configuration

# OpenAI API Key (required for quiz generation)
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost/a1score

# JWT Configuration
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Configuration
ALLOWED_HOSTS=["http://localhost:3000", "http://127.0.0.1:3000"]

# AI Model Configuration (optional)
DEFAULT_AI_MODEL=gpt-3.5-turbo
DEFAULT_NUM_QUESTIONS=5
MAX_QUESTIONS_PER_QUIZ=20
DEFAULT_QUALITY_THRESHOLD=0.7
"""
    
    env_file = Path(".env.template")
    with open(env_file, 'w') as f:
        f.write(env_template)
    
    print(f"✓ Environment template created: {env_file}")
    return True

def main():
    """Main setup function."""
    print("🤖 Setting up AI Quiz Generation System for A1Score...")
    print("=" * 60)
    
    # Check all components
    checks = [
        ("Dependencies", check_dependencies),
        ("NLTK Data", check_nltk_data),
        ("spaCy Model", check_spacy_model),
        ("Database Migrations", run_database_migrations),
        ("Environment Template", create_environment_template),
        ("OpenAI Configuration", check_openai_configuration),
        ("AI Service", test_ai_service),
        ("Quiz Generation Service", test_quiz_generation_service),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n{'='*20} {name} {'='*20}")
        result = check_func()
        results.append((name, result))
    
    # Summary
    print("\n" + "="*60)
    print("📊 SETUP SUMMARY")
    print("="*60)
    
    all_passed = True
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name:.<40} {status}")
        if not result:
            all_passed = False
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 AI Quiz Generation System setup completed successfully!")
        print("\nNext steps:")
        print("1. Set your OpenAI API key: export OPENAI_API_KEY=your_key")
        print("2. Start the FastAPI server: uvicorn main:app --reload")
        print("3. Access the API docs: http://localhost:8000/docs")
        print("4. Test quiz generation: http://localhost:8000/api/quiz-generation/health")
        print("\nExample usage:")
        print("- Generate quiz from content: POST /api/quiz-generation/generate-from-content")
        print("- Generate quiz from document: POST /api/quiz-generation/generate-from-document/{id}")
        print("- Check generation status: GET /api/quiz-generation/status/{quiz_id}")
        print("- Get statistics: GET /api/quiz-generation/statistics")
    else:
        print("❌ AI Quiz Generation System setup failed!")
        print("Please fix the issues above and run the setup again.")
        print("\nCommon solutions:")
        print("- Install missing dependencies: pip install -r requirements.txt")
        print("- Set OpenAI API key: export OPENAI_API_KEY=your_key")
        print("- Download NLTK data: python -c \"import nltk; nltk.download('punkt'); nltk.download('stopwords')\"")
        print("- Install spaCy model: python -m spacy download en_core_web_sm")
        sys.exit(1)

if __name__ == "__main__":
    main()
