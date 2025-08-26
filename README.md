# AI Call Assistant System

A comprehensive system combining **real-time call monitoring** with **intelligent document search** capabilities. Built for call centers to get instant, context-aware assistance during customer interactions.

## 🚀 What's Implemented

### 1. Call Assistant (Main System)
Real-time call data processing with agent notifications:
- **Webhook listener** - Receives live call data from your call center
- **Risk assessment** - Integrates with RAG service for intelligent analysis  
- **WebSocket notifications** - Instant alerts to agents during calls
- **Orchestrated architecture** - All components work together seamlessly

### 2. RAG Service (Document Intelligence)
Complete knowledge base with smart categorization:
- **Document ingestion** - Automatically processes documentation from URLs
- **Query categorization** - Classifies questions into 8 categories (auth, API, troubleshooting, etc.)
- **Semantic search** - Finds relevant information using AI embeddings
- **Intelligent answers** - Context-aware responses based on document content

## 🏃 Quick Start

### Run Call Assistant System
```bash
# Install dependencies
pip install -r requirements.txt

# Start the main system (webhook + WebSocket)
python main.py
```
Access: `http://localhost:5000` (webhook) | `ws://localhost:6789` (WebSocket)

### Run RAG Service  
```bash
# Navigate to RAG service
cd rag_service
pip install -r requirements.txt

# Start the RAG API
python rag_api.py
```
Access: `http://localhost:8000` (full RAG capabilities)

## 🔧 Configuration

Modify `config.py` or set environment variables:
- `RAG_SERVICE_URL` - Connect to your RAG service
- `FLASK_PORT` - Call assistant port (default: 5000)
- `WEBSOCKET_PORT` - WebSocket port (default: 6789)

## 🏗️ Architecture

**Call Assistant Flow:**
```
Call Center → Webhook → RAG Service → Risk Assessment → WebSocket → Agent Alert
```

**RAG Service Flow:**  
```
Documentation URL → Chunk & Store → Vector DB → Categorize Query → Search → Answer
```

### Core Components
- `webhook_listener.py` - Receives call data
- `rag_integration.py` - Communicates with RAG service  
- `websocket_server.py` - Real-time agent communication
- `rag_service/` - Complete document intelligence system

## 🧪 Testing

```bash
# Test RAG categorization
cd rag_service && python test_categorization.py

# Test full RAG system  
cd rag_service && python test_rag.py
```

Perfect for production deployment or development experimentation!
