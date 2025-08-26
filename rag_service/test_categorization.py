"""
Test script for Query Categorization functionality
Demonstrates how queries are classified into different categories
"""
import requests
import json

RAG_API_URL = "http://localhost:8000"

def test_categorization():
    """Test query categorization with various example queries"""
    print("🏷️  Testing Query Categorization")
    print("=" * 60)
    
    # Test queries for different categories
    test_queries = [
        # Authentication queries
        "How do I login to the system?",
        "What are the JWT token requirements?",
        "How to implement OAuth authentication?",
        
        # API queries  
        "What are the available API endpoints?",
        "How to make a POST request to the API?",
        "What parameters does the /users endpoint accept?",
        
        # Configuration queries
        "How do I setup the development environment?",
        "What environment variables need to be configured?",
        "How to install the required dependencies?",
        
        # Troubleshooting queries
        "I'm getting a 500 error, how to fix it?",
        "The application is not working properly",
        "Debug connection timeout issues",
        
        # Technical queries
        "How to implement user registration?",
        "What's the best way to handle database queries?",
        "How do I create a new function?",
        
        # Pricing queries
        "What are the pricing tiers?",
        "How much does the premium plan cost?",
        "What are the free tier limits?",
        
        # Feature queries
        "What features are available in the platform?",
        "What does the analytics dashboard support?",
        "What can I do with the API?",
        
        # General queries
        "Tell me about this product",
        "Getting started guide",
        "Basic overview"
    ]
    
    print(f"Testing {len(test_queries)} different queries...\n")
    
    category_counts = {}
    
    for i, query in enumerate(test_queries, 1):
        try:
            response = requests.post(f"{RAG_API_URL}/categorize", json={"query": query})
            
            if response.status_code == 200:
                data = response.json()
                category = data['category']
                confidence = data['confidence']
                keywords = data['matched_keywords']
                
                # Count categories
                category_counts[category] = category_counts.get(category, 0) + 1
                
                print(f"{i:2d}. Query: '{query}'")
                print(f"    Category: {category} (confidence: {confidence:.2f})")
                print(f"    Keywords: {', '.join(keywords[:3]) if keywords else 'None'}")
                print(f"    Strategy: top_k={data['recommended_search_strategy']['top_k']}, "
                      f"threshold={data['recommended_search_strategy']['similarity_threshold']}")
                print()
                
            else:
                print(f"❌ Failed to categorize: {query}")
                
        except requests.exceptions.ConnectionError:
            print("❌ RAG service not running. Start it with: python rag_api.py")
            return
    
    # Print summary statistics
    print("📊 Categorization Summary:")
    print("-" * 30)
    for category, count in sorted(category_counts.items()):
        print(f"{category:15} : {count:2d} queries")
    
    print(f"\nTotal queries processed: {sum(category_counts.values())}")

def test_search_with_categorization():
    """Test how categorization affects search results"""
    print("\n🔍 Testing Search with Categorization")
    print("=" * 60)
    
    # First, make sure we have some test data (you might need to ingest some docs first)
    test_queries = [
        "How to authenticate users?",  # Should be AUTH category
        "API rate limiting",           # Should be API category
        "Setup configuration"         # Should be CONFIG category
    ]
    
    for query in test_queries:
        try:
            response = requests.post(f"{RAG_API_URL}/search", json={"query": query})
            
            if response.status_code == 200:
                data = response.json()
                print(f"Query: '{query}'")
                print(f"Category: {data.get('category', 'Unknown')}")
                print(f"Confidence: {data.get('category_confidence', 0):.2f}")
                print(f"Results found: {data.get('total_results', 0)}")
                if data.get('results'):
                    best_score = data['results'][0]['similarity_score']
                    print(f"Best match score: {best_score:.3f}")
                print("-" * 40)
                
        except requests.exceptions.ConnectionError:
            print("❌ RAG service not running")
            return

def main():
    """Run categorization tests"""
    print("🚀 Starting Categorization Tests")
    
    # Test health check
    try:
        response = requests.get(f"{RAG_API_URL}/health")
        if response.status_code == 200:
            print("✅ RAG service is healthy\n")
        else:
            print("❌ RAG service health check failed")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to RAG service. Make sure it's running on port 8000")
        return
    
    # Run tests
    test_categorization()
    test_search_with_categorization()
    
    print("\n🎉 Categorization tests completed!")
    print("\nTry the endpoints manually:")
    print("curl -X POST http://localhost:8000/categorize -H 'Content-Type: application/json' -d '{\"query\":\"How to setup authentication?\"}'")

if __name__ == "__main__":
    main() 