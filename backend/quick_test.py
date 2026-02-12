import requests
print("🧪 Quick Chatbot Test")
print("-" * 40)
r = requests.post(
    'http://localhost:8000/api/chatbot/query',
    json={'query': 'What is HIPAA?'},
    timeout=30
)
data = r.json()
print(f"✅ Response: {data['response'][:200]}")
print(f"✅ Factuality: {data['metrics']['factuality']}%")
print(f"✅ Model: {data['metadata']['model']}")
print("\n✅ Chatbot Working!")
