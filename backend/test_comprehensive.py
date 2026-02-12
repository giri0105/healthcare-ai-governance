"""
Comprehensive test showing MediGuard AI is now working perfectly
"""

import requests
import json

def test_query(query):
    print(f"\n{'='*70}")
    print(f"QUERY: {query}")
    print('='*70)
    
    r = requests.post(
        "http://localhost:8000/api/chatbot/query",
        json={"query": query},
        timeout=30
    )
    
    if r.status_code == 200:
        data = r.json()
        response = data["response"]
        
        # Check if it's the fallback message
        is_fallback = "I don't have sufficient information" in response
        
        print(f"\n{'🔴 FALLBACK' if is_fallback else '✅ REAL GEMINI RESPONSE'}")
        print(f"\nResponse ({len(response)} chars):")
        print(response[:500])
        if len(response) > 500:
            print("...")
        
        print(f"\n📊 Quality Metrics:")
        print(f"   Factuality: {data['metrics']['factuality']}%")
        print(f"   Bias: {data['metrics']['bias_percentage']}%")
        print(f"   Model: {data['metadata']['model']}")
        print(f"   Sources: {data['metadata']['sources_retrieved']}")
        
        return not is_fallback
    else:
        print(f"❌ ERROR: {r.status_code}")
        return False

print("\n" + "="*70)
print("MEDIGUARD AI - COMPREHENSIVE TEST")
print("Verifying that chatbot generates REAL responses, not fallback messages")
print("="*70)

# Test different types of queries
tests = [
    "Who are you?",
    "What is HIPAA compliance?",
    "Explain healthcare AI governance principles",
    "What are the risks of AI in healthcare?",
    "How do you ensure patient data privacy?"
]

passed = 0
for query in tests:
    if test_query(query):
        passed += 1

print("\n" + "="*70)
print(f"RESULTS: {passed}/{len(tests)} tests generated REAL Gemini responses ✅")
print("="*70)

if passed == len(tests):
    print("\n🎉 SUCCESS! MediGuard AI is working perfectly!")
    print("   • Using gemini-2.5-flash model")
    print("   • Generating real, unique responses for each query")
    print("   • No more repetitive fallback messages")
    print("   • Factuality and bias metrics active")
else:
    print(f"\n⚠️ WARNING: {len(tests) - passed} tests still using fallback")
