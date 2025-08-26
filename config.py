"""
Configuration settings for AI Call Assistant
"""
import os

# RAG Service Configuration
RAG_SERVICE_URL = os.getenv('RAG_SERVICE_URL', 'http://rag-service-url/api/v1/risk_assessment')
RAG_REQUEST_TIMEOUT = int(os.getenv('RAG_REQUEST_TIMEOUT', '5'))

# Flask Configuration
FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

# WebSocket Configuration
WEBSOCKET_HOST = os.getenv('WEBSOCKET_HOST', 'localhost')
WEBSOCKET_PORT = int(os.getenv('WEBSOCKET_PORT', '6789'))

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO') 