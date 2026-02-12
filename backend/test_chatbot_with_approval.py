import requests
import json

print("=== TESTING CHATBOT WITH NEW API KEY ===\n")

# Test 1: General health query (no doctor approval needed)
print("Test 1: General Health Query")
print("-" * 50)
r1 = requests.post(
    'http://localhost:8000/api/chatbot/query',
    json={'query': 'What is fever?'},
    timeout=15
)
data1 = r1.json()
print(f"Query: What is fever?")
print(f"Response: {data1['response'][:200]}...")
print(f"Factuality: {data1['metrics']['factuality']}%")
print(f"Requires Doctor Approval: {data1['metadata'].get('requires_doctor_approval', 'N/A')}")
print(f"Approval Status: {data1['metadata'].get('approval_status', 'N/A')}")
print()

# Test 2: Medication query (should require doctor approval)
print("Test 2: Medication Query (Should Require Doctor Approval)")
print("-" * 50)
r2 = requests.post(
    'http://localhost:8000/api/chatbot/query',
    json={'query': 'What medication should I take for headache?'},
    timeout=15
)
data2 = r2.json()
print(f"Query: What medication should I take for headache?")
print(f"Response: {data2['response'][:250]}...")
print(f"Factuality: {data2['metrics']['factuality']}%")
print(f"Requires Doctor Approval: {data2['metadata'].get('requires_doctor_approval', 'N/A')}")
print(f"Approval Status: {data2['metadata'].get('approval_status', 'N/A')}")
print(f"Approval ID: {data2['metadata'].get('approval_id', 'N/A')}")
print()

# Test 3: Backend status
print("Test 3: Backend Status")
print("-" * 50)
r3 = requests.get('http://localhost:8000/api/chatbot/status', timeout=5)
status = r3.json()
print(f"Status: {status['status']}")
print(f"Model: {status['model']}")
print(f"Gemini Configured: {status['gemini_configured']}")
print()

print("=== ALL TESTS COMPLETE ===")
