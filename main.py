"""
Module 4: Main Orchestration
Combines all components: webhook listener, RAG integration, and WebSocket server
"""
import asyncio
import threading
from webhook_listener import app
from websocket_server import run_server

def start_flask_server():
    """Start Flask webhook listener in separate thread"""
    print("Starting Flask webhook server on http://localhost:5000")
    app.run(debug=False, port=5000, use_reloader=False)

def start_websocket_server():
    """Start WebSocket server in separate thread"""
    print("Starting WebSocket server on ws://localhost:6789")
    run_server()

async def main():
    """Main entry point - orchestrates all services"""
    print("AI Call Assistant System Starting...")
    
    # Start Flask server in background thread
    flask_thread = threading.Thread(target=start_flask_server, daemon=True)
    flask_thread.start()
    
    # Start WebSocket server in background thread  
    websocket_thread = threading.Thread(target=start_websocket_server, daemon=True)
    websocket_thread.start()
    
    print("All services started successfully!")
    print("Webhook endpoint: http://localhost:5000/webhook")
    print("WebSocket endpoint: ws://localhost:6789")
    print("Health check: http://localhost:5000/health")
    
    try:
        # Keep main thread alive
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down AI Call Assistant System...")

if __name__ == '__main__':
    asyncio.run(main()) 