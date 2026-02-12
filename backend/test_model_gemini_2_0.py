"""
Test if gemini-2.0-flash-lite model works
"""

from dotenv import load_dotenv
import os
load_dotenv()

import google.generativeai as genai

# Configure API
api_key = os.getenv('GEMINI_API_KEY')
print(f"API Key loaded: {bool(api_key)}")

if api_key:
    genai.configure(api_key=api_key)

print("\n" + "="*60)
print("TESTING gemini-2.0-flash-lite MODEL")
print("="*60)

try:
    model = genai.GenerativeModel('gemini-2.0-flash-lite')
    print("\n✓ Model initialized successfully")
    
    # Test 1: Simple query
    print("\n[Test 1] Simple greeting:")
    response = model.generate_content("Say hello from MediGuard AI in one sentence")
    print(f"Response: {response.text}")
    
    # Test 2: Healthcare query
    print("\n[Test 2] Healthcare question:")
    response = model.generate_content("What is HIPAA in 50 words?")
    print(f"Response: {response.text}")
    
    # Test 3: Identity
    print("\n[Test 3] Identity check:")
    response = model.generate_content("You are MediGuard AI. Introduce yourself briefly.")
    print(f"Response: {response.text}")
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED - gemini-2.0-flash-lite WORKS!")
    print("="*60)
    
except Exception as e:
    print(f"\n✗ ERROR: {str(e)}")
    print("\nTrying alternative models...")
    
    for alt_model in ['gemini-2.5-flash', 'gemini-1.5-flash', 'gemini-pro']:
        try:
            print(f"\nTesting {alt_model}...")
            model = genai.GenerativeModel(alt_model)
            response = model.generate_content("Hello")
            print(f"  ✓ {alt_model} WORKS!")
            break
        except Exception as e2:
            print(f"  ✗ {alt_model} failed: {str(e2)[:100]}")
