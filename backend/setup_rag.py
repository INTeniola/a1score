#!/usr/bin/env python3
"""
RAG System Setup Script for A1Score application.
This script helps set up the RAG system with proper database configuration.
"""

import os
import sys
import asyncio
from pathlib import Path

# Add the app directory to the path
sys.path.append(os.path.dirname(__file__))

from app.core.database import engine, SessionLocal
from app.core.config import settings
from app.services.embeddings import EmbeddingsService
from app.services.document_processor import DocumentProcessor
from app.services.vector_store import VectorStore
from app.services.rag_service import RAGService

def check_dependencies():
    """Check if all required dependencies are installed."""
    print("Checking dependencies...")
    
    required_packages = [
        'sentence_transformers',
        'langchain',
        'pypdf2',
        'python_docx',
        'pgvector',
        'numpy',
        'faiss_cpu',
        'tiktoken',
        'aiofiles'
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

def check_pgvector_extension():
    """Check if pgvector extension is available."""
    print("\nChecking pgvector extension...")
    
    try:
        with engine.connect() as conn:
            result = conn.execute("SELECT 1 FROM pg_extension WHERE extname = 'vector'")
            if result.fetchone():
                print("✓ pgvector extension is installed")
                return True
            else:
                print("✗ pgvector extension is not installed")
                print("Install it with: CREATE EXTENSION vector;")
                return False
    except Exception as e:
        print(f"✗ Error checking pgvector: {e}")
        return False

def test_embeddings_service():
    """Test the embeddings service."""
    print("\nTesting embeddings service...")
    
    try:
        embeddings_service = EmbeddingsService()
        
        # Test embedding generation
        test_text = "This is a test document for the RAG system."
        embedding = embeddings_service.generate_embedding(test_text)
        
        print(f"✓ Embeddings service working")
        print(f"  Model: {embeddings_service.model_name}")
        print(f"  Embedding dimension: {len(embedding)}")
        print(f"  Test embedding generated successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing embeddings service: {e}")
        return False

def test_document_processor():
    """Test the document processor."""
    print("\nTesting document processor...")
    
    try:
        processor = DocumentProcessor()
        
        # Create a test text file
        test_file = Path("test_document.txt")
        test_content = """
        This is a test document for the RAG system.
        It contains multiple paragraphs to test text chunking.
        
        The document processor should be able to handle this content
        and split it into appropriate chunks for embedding generation.
        
        Each chunk should maintain context while being small enough
        for efficient processing and retrieval.
        """
        
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        # Test text chunking
        chunks = processor.chunk_text(test_content)
        stats = processor.get_chunk_statistics(chunks)
        
        print(f"✓ Document processor working")
        print(f"  Created {stats['total_chunks']} chunks")
        print(f"  Average chunk size: {stats['avg_chunk_size']} words")
        
        # Clean up test file
        test_file.unlink()
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing document processor: {e}")
        return False

def test_vector_store():
    """Test the vector store."""
    print("\nTesting vector store...")
    
    try:
        db = SessionLocal()
        embeddings_service = EmbeddingsService()
        vector_store = VectorStore(db, embeddings_service)
        
        # Test vector operations
        test_embedding = embeddings_service.generate_embedding("test query")
        
        # Test similarity computation
        embedding1 = embeddings_service.generate_embedding("machine learning")
        embedding2 = embeddings_service.generate_embedding("artificial intelligence")
        similarity = embeddings_service.compute_similarity(embedding1, embedding2)
        
        print(f"✓ Vector store working")
        print(f"  Embedding dimension: {len(test_embedding)}")
        print(f"  Similarity test: {similarity:.3f}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"✗ Error testing vector store: {e}")
        return False

def create_upload_directory():
    """Create the upload directory for documents."""
    print("\nSetting up upload directory...")
    
    try:
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)
        
        # Create .gitkeep to preserve directory in git
        gitkeep = upload_dir / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.touch()
        
        print(f"✓ Upload directory created: {upload_dir.absolute()}")
        return True
        
    except Exception as e:
        print(f"✗ Error creating upload directory: {e}")
        return False

def run_database_migrations():
    """Run database migrations for the RAG system."""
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

def main():
    """Main setup function."""
    print("🚀 Setting up RAG System for A1Score...")
    print("=" * 50)
    
    # Check all components
    checks = [
        ("Dependencies", check_dependencies),
        ("pgvector Extension", check_pgvector_extension),
        ("Upload Directory", create_upload_directory),
        ("Database Migrations", run_database_migrations),
        ("Embeddings Service", test_embeddings_service),
        ("Document Processor", test_document_processor),
        ("Vector Store", test_vector_store),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n{'='*20} {name} {'='*20}")
        result = check_func()
        results.append((name, result))
    
    # Summary
    print("\n" + "="*50)
    print("📊 SETUP SUMMARY")
    print("="*50)
    
    all_passed = True
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name:.<30} {status}")
        if not result:
            all_passed = False
    
    print("\n" + "="*50)
    if all_passed:
        print("🎉 RAG System setup completed successfully!")
        print("\nNext steps:")
        print("1. Start the FastAPI server: uvicorn main:app --reload")
        print("2. Access the API docs: http://localhost:8000/docs")
        print("3. Test the RAG endpoints: http://localhost:8000/api/rag/health")
        print("\nExample usage:")
        print("- Upload documents: POST /api/rag/upload-and-process")
        print("- Search content: POST /api/rag/search")
        print("- Get statistics: GET /api/rag/stats")
    else:
        print("❌ RAG System setup failed!")
        print("Please fix the issues above and run the setup again.")
        sys.exit(1)

if __name__ == "__main__":
    main()
