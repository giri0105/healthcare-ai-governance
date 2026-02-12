"""
Quick test of MediGuard AI with real Gemini model
"""

import requests
import json

print("\n" + "="*70)
print("MEDIGUARD AI - LIVE TEST")
print("="*70)

# Check status
print("\n1. Checking chatbot status...")
r = requests.get("http://localhost:8000/api/chatbot/status")
status = r.json()
print(f"   Status: {status['status']}")
print(f"   Model: {status['model']}")
print(f"   Gemini Configured: {status['gemini_configured']}")
print(f"   Model Initialized: {status['model_initialized']}")

# Test query
print("\n2. Testing query...")
query = "What is healthcare AI governance?"
print(f"   Query: {query}")

r2 = requests.post(
    "http://localhost:8000/api/chatbot/query",
    json={"query": query}
)

if r2.status_code == 200:
    data = r2.json()
    response_text = data["response"]
    
    print(f"\n   ✓ Response ({len(response_text)} chars):")
    print(f"   {response_text[:400]}")
    if len(response_text) > 400:
        print("   ...")
    
    print(f"\n   📊 Metrics:")
    print(f"      Factuality: {data['metrics']['factuality']}%")
    print(f"      Bias: {data['metrics']['bias_percentage']}%")
    print(f"      Confidence: {data['metrics']['confidence']}")
    
    print(f"\n   🤖 Metadata:")
    print(f"      Model: {data['metadata']['model']}")
    print(f"      Sources: {data['metadata']['sources_retrieved']}")
    print(f"      Governance Logged: {data['metadata']['governance_logged']}")
else:
    print(f"   ✗ ERROR: {r2.status_code}")
    print(f"   {r2.text}")

print("\n" + "="*70)
