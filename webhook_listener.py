"""
Module 1: Call Data Capture (Webhook Listener)
Receives real-time call data from call center system via webhooks
"""
from flask import Flask, request, jsonify
from rag_integration import call_rag_service
from websocket_server import send_message_to_agent
import json

app = Flask(__name__)

def process_call_data(call_data):
    """Process incoming call data and trigger RAG service"""
    risk_score = call_rag_service(call_data)
    
    if risk_score:
        message = json.dumps({"risk_score": risk_score, "call_data": call_data})
        send_message_to_agent(message)
    
    return risk_score

@app.route('/webhook', methods=['POST'])
def webhook_listener():
    """Main webhook endpoint for receiving call center data"""
    call_data = request.json
    print(f"Received Call Data: {call_data}")
    
    try:
        risk_score = process_call_data(call_data)
        return jsonify({"status": "success", "risk_score": risk_score}), 200
    except Exception as e:
        print(f"Error processing call data: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000) 