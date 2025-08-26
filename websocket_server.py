"""
Module 3: Real-Time Response to Agent (WebSocket)
Manages WebSocket connections and sends real-time updates to agents
"""
import websockets
import asyncio
import json
from typing import Set

# Store connected agent clients
connected_clients: Set[websockets.WebSocketServerProtocol] = set()

async def register(websocket: websockets.WebSocketServerProtocol):
    """Register new agent connection"""
    connected_clients.add(websocket)
    print(f"Agent connected. Total connections: {len(connected_clients)}")

async def unregister(websocket: websockets.WebSocketServerProtocol):
    """Remove agent connection"""
    connected_clients.discard(websocket)
    print(f"Agent disconnected. Total connections: {len(connected_clients)}")

async def send_message_to_agent(message: str):
    """Broadcast message to all connected agents"""
    if connected_clients:
        disconnected = set()
        for client in connected_clients:
            try:
                await client.send(message)
            except websockets.exceptions.ConnectionClosed:
                disconnected.add(client)
        
        # Clean up disconnected clients
        for client in disconnected:
            connected_clients.discard(client)

async def handle_connection(websocket: websockets.WebSocketServerProtocol, path: str):
    """Handle individual WebSocket connections"""
    await register(websocket)
    try:
        async for message in websocket:
            # Handle incoming messages from agents if needed
            data = json.loads(message)
            print(f"Received from agent: {data}")
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        await unregister(websocket)

async def start_websocket_server():
    """Start the WebSocket server"""
    server = await websockets.serve(handle_connection, "localhost", 6789)
    print("WebSocket server started on ws://localhost:6789")
    await server.wait_closed()

def run_server():
    """Entry point to run WebSocket server"""
    asyncio.run(start_websocket_server())
