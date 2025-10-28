#!/usr/bin/env python3
"""
Simple test script for the Instacart MBA AI Chatbot
"""
import requests
import json
import time

API_BASE_URL = "http://localhost:8000"

def print_response(title, response_data):
    """Pretty print response data."""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)
    print(json.dumps(response_data, indent=2))
    print("="*60 + "\n")


def test_health_check():
    """Test API health."""
    print("Testing health check...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        data = response.json()
        print_response("Health Check", data)
        return data.get("status") == "healthy"
    except Exception as e:
        print(f"Health check failed: {e}")
        return False


def test_schema_info():
    """Test schema info endpoint."""
    print("Testing schema info...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/schema")
        data = response.json()
        print_response("Schema Info", data)
        return True
    except Exception as e:
        print(f"Schema info failed: {e}")
        return False


def test_chat_query(query, session_id="test_session"):
    """Test chat query."""
    print(f"Testing chat query: '{query}'")
    try:
        payload = {
            "message": query,
            "session_id": session_id,
            "include_history": True,
            "stream": False
        }
        
        response = requests.post(
            f"{API_BASE_URL}/api/chat/query",
            json=payload
        )
        
        if response.status_code == 200:
            data = response.json()
            print_response(f"Chat Response - '{query}'", data)
            
            # Print just the response for clarity
            print("\n📝 Bot Response:")
            print(data.get("response", "No response"))
            print()
            return True
        else:
            print(f"Chat query failed with status {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"Chat query failed: {e}")
        return False


def test_conversation_history(session_id):
    """Test conversation history."""
    print(f"Testing conversation history for session {session_id}...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/chat/history/{session_id}")
        data = response.json()
        print_response("Conversation History", data)
        return True
    except Exception as e:
        print(f"History retrieval failed: {e}")
        return False


def main():
    """Run all tests."""
    print("🧪 Instacart MBA AI Chatbot Test Suite")
    print("="*60)
    
    # Wait a bit for server to be ready
    print("Waiting for API to be ready...")
    time.sleep(2)
    
    results = []
    
    # Test 1: Health check
    results.append(("Health Check", test_health_check()))
    time.sleep(1)
    
    # Test 2: Schema info
    results.append(("Schema Info", test_schema_info()))
    time.sleep(1)
    
    # Test 3-6: Chat queries
    test_queries = [
        "What are the top 5 most popular products?",
        "Tell me about the produce department",
        "What time of day do customers order the most?",
        "Which products have the highest reorder rate?"
    ]
    
    session_id = f"test_session_{int(time.time())}"
    
    for query in test_queries:
        results.append((f"Chat Query", test_chat_query(query, session_id)))
        time.sleep(1)  # Rate limiting
    
    # Test 7: Conversation history
    results.append(("Conversation History", test_conversation_history(session_id)))
    
    # Summary
    print("\n" + "="*60)
    print(" Test Summary")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    print("="*60)


if __name__ == "__main__":
    main()

