"""Test Gemini API connection directly"""
import os
import google.generativeai as genai
from dotenv import load_dotenv
import time

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
print(f"🔑 Using API Key: {API_KEY[:20]}...")

try:
    # Configure with longer timeout
    genai.configure(api_key=API_KEY)
    
    print("📋 Available models:")
    for model in genai.list_models():
        print(f"  - {model.name}")
    
    print("\n🤖 Testing gemini-2.0-flash-lite...")
    start_time = time.time()
    model = genai.GenerativeModel('gemini-2.0-flash-lite')
    
    # Simple test query
    response = model.generate_content(
        "Say 'Hello' in one word",
        generation_config={'temperature': 0.7, 'max_output_tokens': 10}
    )
    
    elapsed = time.time() - start_time
    print(f"✅ Response ({elapsed:.2f}s): {response.text}")
    print("✅ Gemini API working correctly!")
    
except Exception as e:
    print(f"❌ Error: {type(e).__name__}: {str(e)}")
    
    # Try fallback model
    try:
        print("\n🔄 Trying gemini-2.5-flash...")
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content("Say 'Hello' in one word")
        print(f"✅ Fallback Response: {response.text}")
        print("✅ Fallback model working!")
    except Exception as e2:
        print(f"❌ Fallback also failed: {type(e2).__name__}: {str(e2)}")
