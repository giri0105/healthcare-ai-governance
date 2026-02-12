"""
Direct Gemini Test - Check Raw API Responses
"""

import google.generativeai as genai
import os

API_KEY = "AIzaSyCgaIb7253Fw2uXs9BGoMYwSDSzMeVRTpA"
genai.configure(api_key=API_KEY)

print("\n" + "="*70)
print("DIRECT GEMINI API TEST")
print("="*70)

# Test with gemini-2.5-flash (current active model)
model = genai.GenerativeModel("gemini-2.5-flash")

queries = [
    "Who are you? Respond as MediGuard AI",
    "What is HIPAA?",
    "Explain healthcare AI governance"
]

for i, query in enumerate(queries, 1):
    print(f"\n[Test {i}] Query: {query}")
    print("-" * 70)
    
    try:
        response = model.generate_content(query)
        
        if response and response.text:
            print(f"✓ SUCCESS - Response length: {len(response.text)} chars")
            print(f"\nResponse: {response.text[:300]}...")
        else:
            print(f"✗ EMPTY RESPONSE")
            print(f"Response object: {response}")
    except Exception as e:
        print(f"✗ ERROR: {str(e)[:200]}")

print("\n" + "="*70)
