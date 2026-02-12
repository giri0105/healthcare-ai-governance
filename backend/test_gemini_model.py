"""
Test Gemini Models
Find which model works with current API key
"""

from dotenv import load_dotenv
import os
load_dotenv()

import google.generativeai as genai

# Configure API
api_key = os.getenv('GEMINI_API_KEY')
print(f"API Key loaded: {bool(api_key)}")
print(f"API Key: {api_key[:20]}..." if api_key else "No API key")

if api_key:
    genai.configure(api_key=api_key)

# Test models
models_to_test = [
    'gemini-2.0-flash-lite',
    'gemini-2.0-flash-lite', 
    'gemini-2.0-flash-exp',
    'gemini-1.5-flash',
    'gemini-pro'
]

print("\n" + "="*60)
print("TESTING GEMINI MODELS")
print("="*60)

working_model = None

for model_name in models_to_test:
    print(f"\nTesting: {model_name}")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say 'Hello from MediGuard AI' in one sentence")
        print(f"  ✓ SUCCESS!")
        print(f"  Response: {response.text[:100]}")
        working_model = model_name
        break
    except Exception as e:
        print(f"  ✗ FAILED: {str(e)[:100]}")

print("\n" + "="*60)
if working_model:
    print(f"✅ WORKING MODEL: {working_model}")
else:
    print("❌ NO WORKING MODEL FOUND")
print("="*60)
