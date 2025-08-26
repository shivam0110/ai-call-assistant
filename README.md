# AI Call Assistant System

Real-time call data integration with RAG service for risk assessment.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the system
python main.py
```

## Endpoints

- **Webhook**: `POST http://localhost:5000/webhook`
- **WebSocket**: `ws://localhost:6789`
- **Health**: `GET http://localhost:5000/health`

## Configuration

Set environment variables or modify `config.py`:

- `RAG_SERVICE_URL`: Your RAG service endpoint
- `FLASK_PORT`: Flask server port (default: 5000)
- `WEBSOCKET_PORT`: WebSocket server port (default: 6789)

## Architecture

1. **webhook_listener.py**: Receives call data via webhooks
2. **rag_integration.py**: Communicates with RAG service
3. **websocket_server.py**: Real-time agent communication
4. **main.py**: Orchestrates all components
