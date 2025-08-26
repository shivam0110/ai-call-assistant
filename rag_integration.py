"""
Module 2: Integration with RAG Service
Handles communication with external RAG service for risk assessment
"""
import requests
import json
from typing import Optional, Dict, Any

RAG_SERVICE_URL = 'http://rag-service-url/api/v1/risk_assessment'
REQUEST_TIMEOUT = 5

def call_rag_service(call_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Send call data to RAG service and return risk assessment"""
    try:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(
            RAG_SERVICE_URL, 
            json=call_data, 
            headers=headers, 
            timeout=REQUEST_TIMEOUT
        )
        
        if response.status_code == 200:
            risk_score = response.json()
            print(f"Risk Score: {risk_score}")
            return risk_score
        else:
            print(f"RAG service error: {response.status_code}")
            return None
            
    except requests.exceptions.Timeout:
        print("Request to RAG service timed out")
        return None
    except requests.exceptions.ConnectionError:
        print("Failed to connect to RAG service")
        return None
    except Exception as e:
        print(f"Error in RAG service call: {e}")
        return None

def validate_call_data(call_data: Dict[str, Any]) -> bool:
    """Validate incoming call data structure"""
    required_fields = ['customer_id', 'agent_id', 'call_start_time']
    return all(field in call_data for field in required_fields)
