# RAG Service - Document Ingestion & Semantic Search

Complete RAG (Retrieval-Augmented Generation) system with document processing and semantic search capabilities.

## Quick Start

```bash
cd rag_service
pip install -r requirements.txt
python rag_api.py
```

Server runs on `http://localhost:8000`

## API Endpoints

### 1. Document Ingestion
```bash
POST /ingest
{
  "url": "https://docs.example.com/documentation"
}
```

### 2. Semantic Search
```bash
POST /search
{
  "query": "How to configure authentication?",
  "top_k": 5
}
```

### 3. Question Answering
```bash
POST /answer
{
  "question": "What are the API rate limits?",
  "top_k": 3
}
```

### 4. Database Stats
```bash
GET /stats
```

### 5. Clear Database
```bash
DELETE /clear
```

## Example Usage

```python
import requests

# Ingest documentation
response = requests.post('http://localhost:8000/ingest', 
    json={'url': 'https://flask.palletsprojects.com/en/2.3.x/'})

# Search for information
response = requests.post('http://localhost:8000/search', 
    json={'query': 'flask routing', 'top_k': 3})

# Get answers
response = requests.post('http://localhost:8000/answer', 
    json={'question': 'How do I create routes in Flask?'})
```

## Architecture

- **Document Processing**: Fetches, cleans, and chunks web content
- **Embeddings**: Uses sentence-transformers for semantic vectors
- **Vector Database**: In-memory storage with cosine similarity search
- **API**: Flask endpoints for ingestion and search

## Features

- URL-based document ingestion
- Automatic text chunking with overlap
- Semantic similarity search
- Simple question answering
- Database management endpoints
