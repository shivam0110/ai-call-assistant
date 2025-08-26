"""
RAG API Service
Provides endpoints for document ingestion and semantic search
"""
from flask import Flask, request, jsonify
from document_processor import DocumentProcessor
from vector_db import InMemoryVectorDB
from query_categorizer import QueryCategorizer
from typing import Dict, Any
import time

app = Flask(__name__)

# Initialize RAG components
doc_processor = DocumentProcessor()
vector_db = InMemoryVectorDB()
categorizer = QueryCategorizer()

@app.route('/ingest', methods=['POST'])
def ingest_document():
    """Endpoint to ingest documents from URLs into vector database"""
    try:
        data = request.json
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Process document
        start_time = time.time()
        processed_chunks = doc_processor.process_document(url)
        
        # Store in vector database
        vector_db.add_documents(processed_chunks)
        
        processing_time = time.time() - start_time
        
        return jsonify({
            'status': 'success',
            'message': f'Successfully ingested {len(processed_chunks)} chunks from {url}',
            'chunks_added': len(processed_chunks),
            'processing_time': round(processing_time, 2),
            'source_url': url
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/search', methods=['POST'])
def search_documents():
    """Endpoint to search documents using semantic similarity with categorization"""
    try:
        data = request.json
        query = data.get('query')
        top_k = data.get('top_k', None)  # Will be set by categorization
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Categorize query first
        category_match = categorizer.categorize_query(query)
        search_strategy = categorizer.get_search_strategy(category_match.category)
        
        # Use category-specific top_k if not provided
        if top_k is None:
            top_k = search_strategy['top_k']
        
        # Generate query embedding
        query_embedding = doc_processor.generate_query_embedding(query)
        
        # Search vector database
        results = vector_db.search(query_embedding, top_k=top_k)
        
        # Filter by similarity threshold based on category
        threshold = search_strategy['similarity_threshold']
        filtered_results = [r for r in results if r['similarity_score'] >= threshold]
        
        # Format response
        formatted_results = []
        for result in filtered_results:
            formatted_results.append({
                'text': result['text'],
                'source_url': result['source_url'],
                'similarity_score': result['similarity_score'],
                'chunk_index': result['chunk_index']
            })
        
        return jsonify({
            'query': query,
            'category': category_match.category.value,
            'category_confidence': category_match.confidence,
            'matched_keywords': category_match.matched_keywords,
            'search_strategy': search_strategy,
            'results': formatted_results,
            'total_results': len(formatted_results)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/answer', methods=['POST'])
def answer_question():
    """Endpoint to answer questions using RAG with context and categorization"""
    try:
        data = request.json
        question = data.get('question')
        top_k = data.get('top_k', None)  # Will be set by categorization
        
        if not question:
            return jsonify({'error': 'Question is required'}), 400
        
        # Categorize question first
        category_match = categorizer.categorize_query(question)
        search_strategy = categorizer.get_search_strategy(category_match.category)
        
        # Use category-specific parameters
        if top_k is None:
            top_k = search_strategy['top_k']
        
        # Search for relevant context
        query_embedding = doc_processor.generate_query_embedding(question)
        context_docs = vector_db.search(query_embedding, top_k=top_k)
        
        # Filter by similarity threshold
        threshold = search_strategy['similarity_threshold']
        context_docs = [doc for doc in context_docs if doc['similarity_score'] >= threshold]
        
        if not context_docs:
            return jsonify({
                'question': question,
                'category': category_match.category.value,
                'answer': f'No relevant information found for {category_match.category.value} questions. Please try rephrasing your question.',
                'context_used': []
            }), 200
        
        # Combine context for answer generation
        context_text = "\n\n".join([doc['text'] for doc in context_docs])
        
        # Category-aware answer generation
        answer = generate_answer(question, context_text, context_docs, category_match)
        
        return jsonify({
            'question': question,
            'category': category_match.category.value,
            'category_confidence': category_match.confidence,
            'category_explanation': categorizer.explain_categorization(question, category_match),
            'answer': answer,
            'context_used': [{
                'text': doc['text'][:200] + '...' if len(doc['text']) > 200 else doc['text'],
                'source': doc['source_url'],
                'similarity': doc['similarity_score']
            } for doc in context_docs]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_answer(question: str, context: str, context_docs: list, category_match) -> str:
    """Category-aware answer generation using context"""
    if not context_docs:
        return f"No information found for {category_match.category.value} related questions."
    
    # Category-specific response formatting
    category_responses = {
        'authentication': "Here's what I found about authentication: ",
        'api': "According to the API documentation: ",
        'configuration': "For configuration setup: ",
        'troubleshooting': "To resolve this issue: ",
        'technical': "Here's how to implement this: ",
        'pricing': "Regarding pricing information: ",
        'features': "About this feature: ",
        'general': "Based on the documentation: "
    }
    
    prefix = category_responses.get(category_match.category.value, "Based on the documentation: ")
    
    # Use best matching context (highest similarity)
    best_context = context_docs[0]['text']
    
    if context_docs[0]['similarity_score'] > 0.8:
        return f"{prefix}{best_context[:400]}..."
    elif context_docs[0]['similarity_score'] > 0.6:
        return f"{prefix}{best_context[:300]}... (Confidence: Medium - you may want to check the source for more details)"
    else:
        return f"I found some potentially relevant information for {category_match.category.value} questions, but it may not directly answer your question. Please refine your query or check: {context_docs[0]['source_url']}"

@app.route('/categorize', methods=['POST'])
def categorize_query():
    """Endpoint to test query categorization"""
    try:
        data = request.json
        query = data.get('query')
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Categorize the query
        category_match = categorizer.categorize_query(query)
        search_strategy = categorizer.get_search_strategy(category_match.category)
        explanation = categorizer.explain_categorization(query, category_match)
        
        return jsonify({
            'query': query,
            'category': category_match.category.value,
            'confidence': category_match.confidence,
            'matched_keywords': category_match.matched_keywords,
            'explanation': explanation,
            'recommended_search_strategy': search_strategy
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get database statistics"""
    stats = vector_db.get_stats()
    sources = vector_db.get_sources()
    
    return jsonify({
        'database_stats': stats,
        'sources': sources
    }), 200

@app.route('/clear', methods=['DELETE'])
def clear_database():
    """Clear all documents from the database"""
    vector_db.clear()
    return jsonify({'message': 'Database cleared successfully'}), 200

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'RAG API',
        'documents_indexed': vector_db.get_document_count()
    }), 200

if __name__ == '__main__':
    print("Starting RAG API Service with Query Categorization...")
    print("Endpoints:")
    print("  POST /ingest - Add documents from URLs")
    print("  POST /search - Search documents (with categorization)")
    print("  POST /answer - Get answers to questions (with categorization)")
    print("  POST /categorize - Test query categorization")
    print("  GET  /stats  - Database statistics")
    print("  DELETE /clear - Clear database")
    print("\nCategorization Features:")
    print("  - Automatic query classification into 8 categories")
    print("  - Category-specific search strategies")
    print("  - Adaptive similarity thresholds")
    
    app.run(debug=True, port=8000) 