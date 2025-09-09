#!/usr/bin/env python3
"""
RAG System Usage Example for A1Score application.
This script demonstrates how to use the RAG system for document processing and search.
"""

import asyncio
import requests
import json
from pathlib import Path
from typing import Dict, Any

# Configuration
API_BASE_URL = "http://localhost:8000"
JWT_TOKEN = "your_jwt_token_here"  # Replace with actual token

class RAGClient:
    """Client for interacting with the RAG API."""
    
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    def upload_document(self, file_path: str) -> Dict[str, Any]:
        """Upload a document for processing."""
        url = f"{self.base_url}/api/rag/upload-and-process"
        
        with open(file_path, 'rb') as f:
            files = {'file': f}
            headers = {"Authorization": self.headers["Authorization"]}
            response = requests.post(url, files=files, headers=headers)
        
        response.raise_for_status()
        return response.json()
    
    def get_processing_status(self, document_id: int) -> Dict[str, Any]:
        """Get the processing status of a document."""
        url = f"{self.base_url}/api/rag/processing-status/{document_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def search_documents(self, query: str, limit: int = 10, similarity_threshold: float = 0.7) -> list:
        """Search for relevant document chunks."""
        url = f"{self.base_url}/api/rag/search"
        data = {
            "query": query,
            "limit": limit,
            "similarity_threshold": similarity_threshold
        }
        response = requests.post(url, json=data, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_document_chunks(self, document_id: int) -> Dict[str, Any]:
        """Get all chunks for a document."""
        url = f"{self.base_url}/api/rag/documents/{document_id}/chunks"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_rag_stats(self) -> Dict[str, Any]:
        """Get RAG system statistics."""
        url = f"{self.base_url}/api/rag/stats"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> Dict[str, Any]:
        """Check RAG system health."""
        url = f"{self.base_url}/api/rag/health"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

def create_sample_documents():
    """Create sample documents for testing."""
    documents_dir = Path("sample_documents")
    documents_dir.mkdir(exist_ok=True)
    
    # Sample document 1: Machine Learning
    ml_doc = documents_dir / "machine_learning.txt"
    ml_content = """
    Machine Learning Fundamentals
    
    Machine learning is a subset of artificial intelligence that focuses on algorithms 
    that can learn from data. There are three main types of machine learning:
    
    1. Supervised Learning: Uses labeled training data to learn a mapping from inputs to outputs.
       Examples include linear regression, decision trees, and neural networks.
    
    2. Unsupervised Learning: Finds hidden patterns in data without labeled examples.
       Examples include clustering algorithms like K-means and dimensionality reduction.
    
    3. Reinforcement Learning: Learns through interaction with an environment using rewards and penalties.
       Examples include Q-learning and policy gradient methods.
    
    Key concepts in machine learning include:
    - Training and testing data
    - Overfitting and underfitting
    - Cross-validation
    - Feature engineering
    - Model evaluation metrics
    """
    
    with open(ml_doc, 'w', encoding='utf-8') as f:
        f.write(ml_content)
    
    # Sample document 2: Data Science
    ds_doc = documents_dir / "data_science.txt"
    ds_content = """
    Data Science Process
    
    Data science is an interdisciplinary field that combines statistics, programming, 
    and domain expertise to extract insights from data. The typical data science process includes:
    
    1. Problem Definition: Clearly define the business problem and success metrics.
    
    2. Data Collection: Gather relevant data from various sources including databases, 
       APIs, web scraping, and surveys.
    
    3. Data Cleaning: Handle missing values, outliers, and inconsistencies in the data.
       This step often takes 60-80% of the total project time.
    
    4. Exploratory Data Analysis (EDA): Understand the data through visualization 
       and statistical analysis to identify patterns and relationships.
    
    5. Feature Engineering: Create new features or transform existing ones to improve model performance.
    
    6. Model Building: Apply appropriate machine learning algorithms to solve the problem.
    
    7. Model Evaluation: Assess model performance using appropriate metrics and validation techniques.
    
    8. Deployment: Integrate the model into production systems for real-world use.
    
    Popular tools in data science include Python (pandas, scikit-learn), R, SQL, 
    and visualization libraries like matplotlib and seaborn.
    """
    
    with open(ds_doc, 'w', encoding='utf-8') as f:
        f.write(ds_content)
    
    # Sample document 3: Deep Learning
    dl_doc = documents_dir / "deep_learning.txt"
    dl_content = """
    Deep Learning and Neural Networks
    
    Deep learning is a subset of machine learning that uses artificial neural networks 
    with multiple layers to model and understand complex patterns in data.
    
    Neural Network Architecture:
    - Input Layer: Receives the raw data
    - Hidden Layers: Process the data through weighted connections and activation functions
    - Output Layer: Produces the final prediction or classification
    
    Types of Neural Networks:
    1. Feedforward Neural Networks: Basic networks where data flows in one direction
    2. Convolutional Neural Networks (CNNs): Specialized for image processing and computer vision
    3. Recurrent Neural Networks (RNNs): Designed for sequential data like text and time series
    4. Long Short-Term Memory (LSTM): Advanced RNN that can learn long-term dependencies
    5. Transformer Networks: State-of-the-art architecture for natural language processing
    
    Training Process:
    - Forward Propagation: Data flows through the network to produce predictions
    - Loss Calculation: Compare predictions with actual values using loss functions
    - Backpropagation: Calculate gradients and update weights to minimize loss
    - Optimization: Use algorithms like Adam or SGD to efficiently update parameters
    
    Applications of deep learning include image recognition, natural language processing, 
    speech recognition, autonomous vehicles, and medical diagnosis.
    """
    
    with open(dl_doc, 'w', encoding='utf-8') as f:
        f.write(dl_content)
    
    print(f"Created sample documents in {documents_dir}")
    return [ml_doc, ds_doc, dl_doc]

async def wait_for_processing(client: RAGClient, document_id: int, timeout: int = 300):
    """Wait for document processing to complete."""
    import time
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        status = client.get_processing_status(document_id)
        print(f"Processing status: {status['status']} - {status['message']} ({status['progress']}%)")
        
        if status['status'] == 'completed':
            print("✅ Document processing completed!")
            return status
        elif status['status'] == 'error':
            print(f"❌ Document processing failed: {status['message']}")
            return status
        
        await asyncio.sleep(2)
    
    print("⏰ Processing timeout reached")
    return None

def demonstrate_rag_system():
    """Demonstrate the RAG system functionality."""
    print("🚀 RAG System Demonstration")
    print("=" * 50)
    
    # Initialize client
    client = RAGClient(API_BASE_URL, JWT_TOKEN)
    
    # Check system health
    print("\n1. Health Check")
    try:
        health = client.health_check()
        print(f"✅ System Status: {health['status']}")
        print(f"   Embeddings Service: {health.get('embeddings_service', 'unknown')}")
        print(f"   Embedding Dimension: {health.get('embedding_dimension', 'unknown')}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Create sample documents
    print("\n2. Creating Sample Documents")
    sample_files = create_sample_documents()
    
    # Upload and process documents
    print("\n3. Uploading and Processing Documents")
    document_ids = []
    
    for file_path in sample_files:
        try:
            print(f"📄 Uploading {file_path.name}...")
            result = client.upload_document(str(file_path))
            document_id = result['document_id']
            document_ids.append(document_id)
            print(f"   Document ID: {document_id}")
            print(f"   Status: {result['status']}")
            
            # Wait for processing
            print(f"   Waiting for processing...")
            asyncio.run(wait_for_processing(client, document_id))
            
        except Exception as e:
            print(f"❌ Error uploading {file_path.name}: {e}")
    
    # Get system statistics
    print("\n4. System Statistics")
    try:
        stats = client.get_rag_stats()
        print(f"📊 Total Chunks: {stats['vector_store']['total_chunks']}")
        print(f"📊 Documents with Chunks: {stats['vector_store']['documents_with_chunks']}")
        print(f"📊 Average Chunks per Document: {stats['vector_store']['average_chunks_per_document']}")
        print(f"📊 Embedding Dimension: {stats['vector_store']['embedding_dimension']}")
    except Exception as e:
        print(f"❌ Error getting statistics: {e}")
    
    # Demonstrate semantic search
    print("\n5. Semantic Search Examples")
    
    search_queries = [
        "What is supervised learning?",
        "How do neural networks work?",
        "What is the data science process?",
        "machine learning algorithms",
        "deep learning applications"
    ]
    
    for query in search_queries:
        try:
            print(f"\n🔍 Query: '{query}'")
            results = client.search_documents(query, limit=3)
            
            if results:
                for i, result in enumerate(results, 1):
                    print(f"   {i}. Similarity: {result['similarity']:.3f}")
                    print(f"      Document: {result['document_title']}")
                    print(f"      Content: {result['content'][:100]}...")
            else:
                print("   No results found")
                
        except Exception as e:
            print(f"❌ Error searching: {e}")
    
    # Get document chunks
    print("\n6. Document Chunks")
    for doc_id in document_ids:
        try:
            chunks_info = client.get_document_chunks(doc_id)
            print(f"📄 Document {doc_id}: {chunks_info['total_chunks']} chunks")
        except Exception as e:
            print(f"❌ Error getting chunks for document {doc_id}: {e}")
    
    print("\n🎉 RAG System demonstration completed!")
    print("\nNext steps:")
    print("- Try uploading your own documents")
    print("- Experiment with different search queries")
    print("- Explore the API documentation at http://localhost:8000/docs")

if __name__ == "__main__":
    # Check if JWT token is provided
    if JWT_TOKEN == "your_jwt_token_here":
        print("❌ Please update the JWT_TOKEN variable with a valid token")
        print("You can get a token by:")
        print("1. Registering a user: POST /api/auth/register")
        print("2. Logging in: POST /api/auth/login")
        print("3. Using the returned access_token")
        sys.exit(1)
    
    demonstrate_rag_system()
