#!/usr/bin/env python3
"""
Content Explanation System Usage Example for A1Score application.
This script demonstrates how to use the content explanation system with the Feynman Technique.
"""

import requests
import json
import time
from typing import Dict, Any

# Configuration
API_BASE_URL = "http://localhost:8000"
JWT_TOKEN = "your_jwt_token_here"  # Replace with actual token

class ContentExplanationClient:
    """Client for interacting with the Content Explanation API."""
    
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    def explain_content(
        self,
        content: str,
        explanation_type: str = "feynman",
        complexity_level: str = "intermediate",
        document_id: int = None,
        target_audience: str = "general",
        use_rag_context: bool = True
    ) -> Dict[str, Any]:
        """Generate a content explanation."""
        url = f"{self.base_url}/api/explanations/explain"
        data = {
            "content": content,
            "explanation_type": explanation_type,
            "complexity_level": complexity_level,
            "target_audience": target_audience,
            "use_rag_context": use_rag_context
        }
        
        if document_id:
            data["document_id"] = document_id
        
        response = requests.post(url, json=data, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_explanation(self, explanation_id: int) -> Dict[str, Any]:
        """Get a specific explanation by ID."""
        url = f"{self.base_url}/api/explanations/{explanation_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_my_explanations(self, limit: int = 50, offset: int = 0) -> list:
        """Get all explanations for the current user."""
        url = f"{self.base_url}/api/explanations/"
        params = {"limit": limit, "offset": offset}
        response = requests.get(url, params=params, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_learning_paths(self, limit: int = 50, offset: int = 0) -> list:
        """Get learning paths for the current user."""
        url = f"{self.base_url}/api/explanations/learning-paths/"
        params = {"limit": limit, "offset": offset}
        response = requests.get(url, params=params, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def update_learning_progress(self, learning_path_id: int, completed_step: int) -> Dict[str, Any]:
        """Update learning path progress."""
        url = f"{self.base_url}/api/explanations/learning-paths/{learning_path_id}/progress"
        data = {"completed_step": completed_step}
        response = requests.put(url, json=data, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def submit_feedback(
        self,
        explanation_id: int,
        rating: int,
        helpfulness_score: int,
        clarity_score: int,
        feedback_text: str = None,
        was_too_simple: bool = False,
        was_too_complex: bool = False,
        needed_more_examples: bool = False,
        needed_more_analogies: bool = False
    ) -> Dict[str, Any]:
        """Submit feedback for an explanation."""
        url = f"{self.base_url}/api/explanations/{explanation_id}/feedback"
        data = {
            "rating": rating,
            "helpfulness_score": helpfulness_score,
            "clarity_score": clarity_score,
            "feedback_text": feedback_text,
            "was_too_simple": was_too_simple,
            "was_too_complex": was_too_complex,
            "needed_more_examples": needed_more_examples,
            "needed_more_analogies": needed_more_analogies
        }
        response = requests.post(url, json=data, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get explanation statistics."""
        url = f"{self.base_url}/api/explanations/statistics"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> Dict[str, Any]:
        """Check explanation service health."""
        url = f"{self.base_url}/api/explanations/health"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

def demonstrate_content_explanation():
    """Demonstrate the content explanation system."""
    print("🧠 Content Explanation System Demonstration")
    print("=" * 60)
    
    # Initialize client
    client = ContentExplanationClient(API_BASE_URL, JWT_TOKEN)
    
    # Check service health
    print("\n1. Health Check")
    try:
        health = client.health_check()
        print(f"✅ Service Status: {health['status']}")
        print(f"   OpenAI Configured: {health.get('openai_configured', False)}")
        print(f"   Feynman Explainer: {health.get('feynman_explainer', 'unknown')}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Sample complex content for explanation
    complex_content = """
    Quantum mechanics is a fundamental theory in physics that describes the physical properties 
    of nature at the scale of atoms and subatomic particles. It is the foundation of all quantum 
    physics including quantum chemistry, quantum field theory, quantum technology, and quantum 
    information science. The mathematical formulations of quantum mechanics are abstract and 
    require advanced mathematical knowledge including linear algebra, differential equations, 
    and complex analysis. The theory introduces several counterintuitive concepts such as 
    wave-particle duality, quantum superposition, quantum entanglement, and the uncertainty 
    principle. These phenomena have been experimentally verified and are essential for 
    understanding the behavior of matter and energy at the quantum level.
    """
    
    # Generate explanations with different complexity levels
    print("\n2. Generate Explanations with Different Complexity Levels")
    
    complexity_levels = ["beginner", "intermediate", "advanced"]
    explanation_ids = []
    
    for complexity in complexity_levels:
        try:
            print(f"\n📚 Generating {complexity} explanation...")
            result = client.explain_content(
                content=complex_content,
                explanation_type="feynman",
                complexity_level=complexity,
                target_audience="student"
            )
            
            explanation_id = result['explanation_id']
            explanation_ids.append(explanation_id)
            
            print(f"   ✅ {complexity.title()} explanation created (ID: {explanation_id})")
            print(f"   Generation Time: {result['generation_time']:.2f} seconds")
            print(f"   Quality Metrics:")
            metrics = result['quality_metrics']
            print(f"     - Readability Improvement: {metrics.get('readability_improvement', 0):.1f}")
            print(f"     - Complexity Reduction: {metrics.get('complexity_reduction', 0):.2f}")
            
            # Show simplified explanation preview
            simplified = result['simplified_explanation']
            preview = simplified[:150] + "..." if len(simplified) > 150 else simplified
            print(f"   Preview: {preview}")
            
        except Exception as e:
            print(f"   ❌ Error generating {complexity} explanation: {e}")
    
    # Demonstrate key concepts and analogies
    if explanation_ids:
        print("\n3. Explore Explanation Details")
        try:
            explanation_id = explanation_ids[0]  # Use first explanation
            explanation = client.get_explanation(explanation_id)
            
            print(f"📖 Detailed explanation for ID {explanation_id}:")
            
            # Show key concepts
            print(f"\n🔑 Key Concepts ({len(explanation['key_concepts'])}):")
            for i, concept in enumerate(explanation['key_concepts'][:3], 1):
                print(f"   {i}. {concept['term']}: {concept['definition']}")
            
            # Show analogies
            print(f"\n🎨 Analogies ({len(explanation['analogies'])}):")
            for i, analogy in enumerate(explanation['analogies'][:2], 1):
                print(f"   {i}. {analogy['concept']}: {analogy['analogy'][:100]}...")
            
            # Show learning path
            if explanation.get('step_by_step_breakdown'):
                print(f"\n📋 Learning Path ({len(explanation['step_by_step_breakdown'])} steps):")
                for step in explanation['step_by_step_breakdown'][:3]:
                    print(f"   Step {step['step_number']}: {step['title']}")
                    print(f"     - {step['content'][:80]}...")
                    print(f"     - Estimated time: {step.get('estimated_time', 0)} minutes")
            
        except Exception as e:
            print(f"❌ Error getting explanation details: {e}")
    
    # Demonstrate learning path progress tracking
    print("\n4. Learning Path Progress Tracking")
    try:
        learning_paths = client.get_learning_paths(limit=5)
        
        if learning_paths:
            print(f"📚 Found {len(learning_paths)} learning paths")
            
            for path in learning_paths[:2]:
                print(f"\n   Path: {path['path_name']}")
                print(f"   Progress: {path['progress_percentage']:.1f}%")
                print(f"   Current Step: {path['current_step']}")
                print(f"   Estimated Duration: {path.get('estimated_duration', 0)} minutes")
                
                # Simulate progress update
                if path['current_step'] < 3:
                    new_step = path['current_step'] + 1
                    print(f"   📈 Updating progress to step {new_step}...")
                    
                    try:
                        update_result = client.update_learning_progress(path['id'], new_step)
                        print(f"   ✅ Progress updated: {update_result['message']}")
                    except Exception as e:
                        print(f"   ❌ Error updating progress: {e}")
        else:
            print("   No learning paths found")
            
    except Exception as e:
        print(f"❌ Error with learning paths: {e}")
    
    # Demonstrate feedback system
    print("\n5. Feedback System")
    if explanation_ids:
        try:
            explanation_id = explanation_ids[0]
            print(f"💬 Submitting feedback for explanation {explanation_id}...")
            
            feedback_result = client.submit_feedback(
                explanation_id=explanation_id,
                rating=5,
                helpfulness_score=5,
                clarity_score=4,
                feedback_text="Excellent explanation! Very clear and helpful.",
                needed_more_analogies=False
            )
            
            print(f"   ✅ Feedback submitted: {feedback_result['message']}")
            
        except Exception as e:
            print(f"   ❌ Error submitting feedback: {e}")
    
    # Get user's explanations
    print("\n6. User's Explanations")
    try:
        explanations = client.get_my_explanations(limit=10)
        print(f"📚 Found {len(explanations)} explanations")
        
        for explanation in explanations[:3]:
            print(f"\n   • {explanation['explanation_type'].title()} explanation")
            print(f"     ID: {explanation['id']}, Complexity: {explanation['complexity_level']}")
            print(f"     Rating: {explanation.get('user_rating', 'N/A')}, Usage: {explanation['usage_count']}")
            print(f"     Readability: {explanation.get('readability_score', 'N/A')}")
            
    except Exception as e:
        print(f"❌ Error getting explanations: {e}")
    
    # Get statistics
    print("\n7. Explanation Statistics")
    try:
        stats = client.get_statistics()
        print(f"📊 Statistics:")
        print(f"   Total Explanations: {stats['total_explanations']}")
        print(f"   Average Rating: {stats['average_rating']:.2f}")
        print(f"   Average Readability: {stats['average_readability']:.1f}")
        print(f"   Total Usage: {stats['total_usage']}")
        
        print(f"   Complexity Distribution:")
        for complexity, count in stats['complexity_distribution'].items():
            print(f"     {complexity.title()}: {count}")
        
        print(f"   Type Distribution:")
        for exp_type, count in stats['explanation_type_distribution'].items():
            print(f"     {exp_type.title()}: {count}")
        
    except Exception as e:
        print(f"❌ Error getting statistics: {e}")
    
    print("\n🎉 Content Explanation System demonstration completed!")
    print("\nNext steps:")
    print("- Try explaining your own complex content")
    print("- Experiment with different complexity levels")
    print("- Use learning paths to track your progress")
    print("- Provide feedback to improve explanation quality")

def create_sample_complex_content():
    """Create sample complex content for testing."""
    content_samples = {
        "machine_learning": """
        Machine learning is a subset of artificial intelligence that focuses on algorithms 
        that can learn from data without being explicitly programmed. It involves statistical 
        techniques that enable computers to improve their performance on a specific task 
        through experience. The process typically involves training a model on a dataset, 
        validating its performance, and then deploying it to make predictions on new data. 
        Common approaches include supervised learning, unsupervised learning, and reinforcement 
        learning, each with distinct methodologies and applications.
        """,
        
        "blockchain": """
        Blockchain is a distributed ledger technology that maintains a continuously growing 
        list of records, called blocks, which are linked and secured using cryptography. 
        Each block contains a cryptographic hash of the previous block, a timestamp, and 
        transaction data. This design makes blockchains inherently resistant to modification 
        of the data, as any change to a block would require changing all subsequent blocks. 
        The technology enables decentralized consensus and has applications beyond cryptocurrency, 
        including supply chain management, smart contracts, and digital identity verification.
        """,
        
        "neural_networks": """
        Artificial neural networks are computing systems inspired by biological neural networks. 
        They consist of interconnected nodes (neurons) that process information using a 
        connectionist approach to computation. Each connection between neurons can transmit 
        a signal, and the signal at a connection is a real number. The output of each neuron 
        is computed by some non-linear function of the sum of its inputs. Networks learn by 
        adjusting the weights of connections between neurons through a process called backpropagation, 
        which minimizes the difference between predicted and actual outputs.
        """
    }
    
    return content_samples

if __name__ == "__main__":
    # Check if JWT token is provided
    if JWT_TOKEN == "your_jwt_token_here":
        print("❌ Please update the JWT_TOKEN variable with a valid token")
        print("You can get a token by:")
        print("1. Registering a user: POST /api/auth/register")
        print("2. Logging in: POST /api/auth/login")
        print("3. Using the returned access_token")
        exit(1)
    
    demonstrate_content_explanation()
