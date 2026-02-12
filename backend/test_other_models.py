"""Test other Gemini models"""
import os
import google.generativeai as genai
from dotenv import load_dotenv
import time

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Models to try in order of preference
models_to_try = [
    'gemini-2.0-flash',
    'gemini-flash-latest',
    'gemini-pro-latest',
    'gemma-3-1b-it',
]

for model_name in models_to_try:
    try:
        print(f"\n🤖 Testing {model_name}...")
        start_time = time.time()
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say 'Hello' in one word")
        elapsed = time.time() - start_time
        print(f"✅ SUCCESS ({elapsed:.2f}s): {response.text}")
        print(f"✅ {model_name} is working!")
        break
    except Exception as e:
        error_msg = str(e)
        if 'ResourceExhausted' in error_msg or '429' in error_msg:
            print(f"❌ Quota exceeded")
        else:
            print(f"❌ Error: {type(e).__name__}: {error_msg[:100]}")
else:
    print("\n❌ All models exhausted. You need to:")
    print("   1. Wait for quota reset (24 hours)")
    print("   2. Use a different API key")
    print("   3. Upgrade to paid tier")
