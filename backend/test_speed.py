"""Quick test script to measure chatbot response speed"""
import requests
import time

def test_chatbot_speed():
    print("🚀 Testing optimized chatbot speed...\n")
    
    test_queries = [
        "What is fever?",
        "Tell me about HIPAA compliance",
        "How to manage pain?"
    ]
    
    for query in test_queries:
        print(f"Query: {query}")
        start = time.time()
        
        try:
            response = requests.post(
                "http://localhost:8000/api/chatbot/query",
                json={"query": query},
                timeout=30
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Response time: {elapsed:.2f}s")
                print(f"   Response length: {len(data.get('response', ''))} chars")
                print(f"   Sources used: {data.get('metadata', {}).get('sources_retrieved', 0)}")
                print(f"   Model: {data.get('metadata', {}).get('model', 'unknown')}")
                print()
            else:
                print(f"❌ Error: {response.status_code}")
                print()
        except Exception as e:
            print(f"❌ Failed: {str(e)}")
            print()

if __name__ == "__main__":
    test_chatbot_speed()
