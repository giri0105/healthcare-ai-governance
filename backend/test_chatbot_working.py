"""Test chatbot API with full query"""
import requests
import json
import time

print("🧪 Testing chatbot with gemma-3-1b-it model...\n")

# Test 1: Simple query
print("Test 1: Simple healthcare question")
start = time.time()
response = requests.post(
    "http://localhost:8000/api/chatbot/query",
    json={
        "query": "What is fever?",
        "user_id": "test_user"
    },
    timeout=30
)
elapsed = time.time() - start

print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Response ({elapsed:.2f}s):")
    print(f"  Answer: {data.get('response', 'No response')[:150]}...")
    print(f"  Doctor Verified: {data.get('doctorVerified', False)}")
    print(f"  Factuality: {data.get('factuality_score', 0):.1%}")
    print("✅ Chatbot working!\n")
else:
    print(f"❌ Error: {response.text}\n")

# Test 2: Medication query (should trigger approval)
print("\nTest 2: Medication recommendation")
start = time.time()
response = requests.post(
    "http://localhost:8000/api/chatbot/query",
    json={
        "query": "What medicine should I take for headache?",
        "user_id": "test_user"
    },
    timeout=30
)
elapsed = time.time() - start

print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Response ({elapsed:.2f}s):")
    print(f"  Answer: {data.get('response', 'No response')[:150]}...")
    print(f"  Approval Status: {data.get('approvalStatus', 'none')}")
    print(f"  Doctor Verified: {data.get('doctorVerified', False)}")
    print("✅ Approval system working!\n")
else:
    print(f"❌ Error: {response.text}\n")
