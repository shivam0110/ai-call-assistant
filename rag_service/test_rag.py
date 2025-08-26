"""
Test script for RAG Service
Demonstrates document ingestion and search capabilities
"""
import requests
import time

RAG_API_URL = "http://localhost:8000"

def test_ingestion():
    """Test document ingestion"""
    print("🔄 Testing document ingestion...")
    
    # Test URLs (replace with actual documentation URLs)
    test_urls = [
        "https://flask.palletsprojects.com/en/2.3.x/quickstart/",
        "https://docs.python.org/3/tutorial/introduction.html"
    ]
    
    for url in test_urls:
        try:
            response = requests.post(f"{RAG_API_URL}/ingest", json={"url": url})
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Ingested {data['chunks_added']} chunks from {url}")
            else:
                print(f"❌ Failed to ingest {url}: {response.text}")
        except requests.exceptions.ConnectionError:
            print("❌ RAG service not running. Start it with: python rag_api.py")
            return False
    
    return True

def test_search():
    """Test semantic search"""
    print("\n🔍 Testing semantic search...")
    
    test_queries = [
        "How to create a Flask application?",
        "Python variables and data types",
        "API routing in Flask"
    ]
    
    for query in test_queries:
        response = requests.post(f"{RAG_API_URL}/search", json={
            "query": query,
            "top_k": 3
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n🔍 Query: {query}")
            print(f"📊 Found {data['total_results']} results:")
            
            for i, result in enumerate(data['results'][:2], 1):
                print(f"  {i}. Score: {result['similarity_score']:.3f}")
                print(f"     Text: {result['text'][:150]}...")
                print(f"     Source: {result['source_url']}")
        else:
            print(f"❌ Search failed: {response.text}")

def test_question_answering():
    """Test question answering"""
    print("\n💬 Testing question answering...")
    
    questions = [
        "What is Flask?",
        "How do I define variables in Python?",
        "What are Flask routes?"
    ]
    
    for question in questions:
        response = requests.post(f"{RAG_API_URL}/answer", json={
            "question": question,
            "top_k": 3
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n❓ Question: {question}")
            print(f"💡 Answer: {data['answer'][:200]}...")
            print(f"📚 Used {len(data['context_used'])} context sources")
        else:
            print(f"❌ Answer failed: {response.text}")

def test_stats():
    """Test database statistics"""
    print("\n📊 Testing database stats...")
    
    response = requests.get(f"{RAG_API_URL}/stats")
    if response.status_code == 200:
        data = response.json()
        stats = data['database_stats']
        print(f"📈 Database Statistics:")
        print(f"  - Total documents: {stats['total_documents']}")
        print(f"  - Unique sources: {stats['unique_sources']}")
        print(f"  - Embedding dimension: {stats['embedding_dimension']}")
        print(f"  - Sources: {', '.join(data['sources'][:3])}...")
    else:
        print(f"❌ Stats failed: {response.text}")

def main():
    """Run all tests"""
    print("🚀 Starting RAG Service Tests")
    print("=" * 50)
    
    # Test health check
    try:
        response = requests.get(f"{RAG_API_URL}/health")
        if response.status_code == 200:
            print("✅ RAG service is healthy")
        else:
            print("❌ RAG service health check failed")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to RAG service. Make sure it's running on port 8000")
        return
    
    # Run tests
    if test_ingestion():
        time.sleep(2)  # Wait for processing
        test_search()
        test_question_answering()
        test_stats()
    
    print("\n" + "=" * 50)
    print("🎉 Tests completed!")

if __name__ == "__main__":
    main() 