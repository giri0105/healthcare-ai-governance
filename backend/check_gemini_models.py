"""
Check available Gemini models
"""
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if api_key:
    print(f"✅ API Key: {api_key[:8]}...{api_key[-4:]}\n")
    
    genai.configure(api_key=api_key)
    
    print("Available Gemini Models:\n")
    try:
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                print(f"  • {model.name}")
                print(f"    Display Name: {model.display_name}")
                print(f"    Description: {model.description[:80]}...")
                print()
    except Exception as e:
        print(f"Error: {str(e)}")
else:
    print("❌ No API key found")
