"""
Comprehensive Integration Test
Tests Watsonx.governance and Google Gemini API integration
"""
import asyncio
import httpx
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_watsonx_authentication():
    """Test IBM Watsonx authentication with provided API key"""
    print("\n" + "=" * 70)
    print("🔐 TESTING WATSONX.GOVERNANCE AUTHENTICATION")
    print("=" * 70)
    
    api_key = os.getenv("WATSONX_GOVERNANCE_API_KEY")
    
    if not api_key:
        print("❌ WATSONX_GOVERNANCE_API_KEY not found in environment")
        return False
    
    print(f"✅ API Key found: {api_key[:8]}...{api_key[-4:]}")
    
    try:
        # Get IBM Cloud IAM token
        iam_url = "https://iam.cloud.ibm.com/identity/token"
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            print("\n📡 Requesting IAM token...")
            response = await client.post(
                iam_url,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data={
                    "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                    "apikey": api_key
                }
            )
            
            if response.status_code == 200:
                token_data = response.json()
                access_token = token_data.get("access_token")
                expires_in = token_data.get("expires_in")
                
                print("✅ Authentication SUCCESSFUL!")
                print(f"   Token Type: {token_data.get('token_type')}")
                print(f"   Expires In: {expires_in} seconds ({expires_in // 60} minutes)")
                print(f"   Access Token: {access_token[:20]}...{access_token[-10:]}")
                print(f"   IMS User ID: {token_data.get('ims_user_id')}")
                
                return True
            else:
                print(f"❌ Authentication FAILED!")
                print(f"   Status Code: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Error during authentication: {str(e)}")
        return False


async def test_gemini_api():
    """Test Google Gemini API integration"""
    print("\n" + "=" * 70)
    print("🤖 TESTING GOOGLE GEMINI API")
    print("=" * 70)
    
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("❌ GEMINI_API_KEY not found in environment")
        return False
    
    print(f"✅ API Key found: {api_key[:8]}...{api_key[-4:]}")
    
    try:
        import google.generativeai as genai
        
        print("\n📡 Configuring Gemini...")
        genai.configure(api_key=api_key)
        
        print("✅ Configuration successful!")
        
        # Test with a simple query
        print("\n🧪 Testing with sample query...")
        model = genai.GenerativeModel('gemini-2.0-flash-lite')
        
        response = model.generate_content("What is healthcare AI governance in one sentence?")
        
        print("✅ Gemini response received!")
        print(f"\n   Query: 'What is healthcare AI governance in one sentence?'")
        print(f"   Response: {response.text[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing Gemini API: {str(e)}")
        return False


async def test_backend_endpoints():
    """Test backend endpoints"""
    print("\n" + "=" * 70)
    print("🌐 TESTING BACKEND ENDPOINTS")
    print("=" * 70)
    
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        
        # Test 1: Chatbot status
        print("\n1️⃣ Testing Chatbot Status Endpoint...")
        try:
            response = await client.get(f"{base_url}/api/chatbot/status")
            if response.status_code == 200:
                status = response.json()
                print(f"   ✅ Status: {status.get('status')}")
                print(f"   🤖 Gemini Configured: {status.get('gemini_configured')}")
                print(f"   📦 Model: {status.get('model')}")
                print(f"   🎯 Features: {list(status.get('features', {}).keys())}")
            else:
                print(f"   ⚠️  Status Code: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Test 2: Chatbot query (with Gemini)
        print("\n2️⃣ Testing Chatbot Query Endpoint...")
        try:
            response = await client.post(
                f"{base_url}/api/chatbot/query",
                json={"query": "What is HIPAA compliance?"}
            )
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Query successful!")
                print(f"   📄 Response length: {len(data.get('response', ''))} characters")
                print(f"   📊 Factuality: {data.get('metrics', {}).get('factuality')}%")
                print(f"   ⚖️  Bias: {data.get('metrics', {}).get('bias_percentage')}%")
                print(f"   📚 Sources: {len(data.get('sources', []))} documents")
                print(f"   🔍 Model: {data.get('metadata', {}).get('model')}")
            else:
                print(f"   ⚠️  Status Code: {response.status_code}")
                error = response.json()
                print(f"   📝 Detail: {error.get('detail')}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Test 3: Notifications
        print("\n3️⃣ Testing Notifications Endpoint...")
        try:
            response = await client.get(f"{base_url}/api/notifications/count")
            if response.status_code == 200:
                count = response.json()
                print(f"   ✅ Notifications working!")
                print(f"   📬 Total pending: {count.get('total')}")
                print(f"   📊 Breakdown: {count.get('by_type')}")
            else:
                print(f"   ⚠️  Status Code: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Test 4: Policies
        print("\n4️⃣ Testing Policies Endpoint...")
        try:
            response = await client.get(f"{base_url}/api/policies")
            if response.status_code == 200:
                policies = response.json()
                print(f"   ✅ Policies API working!")
                print(f"   📋 Policies found: {len(policies)}")
            else:
                print(f"   ⚠️  Status Code: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")


async def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("🚀 HEALTHCARE AI GOVERNANCE - INTEGRATION TEST")
    print("=" * 70)
    
    # Test Watsonx
    watsonx_ok = await test_watsonx_authentication()
    
    # Test Gemini
    gemini_ok = await test_gemini_api()
    
    # Test Backend
    await test_backend_endpoints()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    print(f"\n✅ Watsonx.governance Authentication: {'PASSED' if watsonx_ok else 'FAILED'}")
    print(f"✅ Google Gemini API: {'PASSED' if gemini_ok else 'FAILED'}")
    print("\n💡 Next Steps:")
    
    if watsonx_ok and gemini_ok:
        print("   🎉 All integrations working! Your platform is fully operational.")
        print("\n   You can now:")
        print("   1. Upload policy documents (NEW POLICY button)")
        print("   2. Check notifications (Bell icon)")
        print("   3. Chat with AI assistant (AI Chatbot page)")
    else:
        if not watsonx_ok:
            print("   ⚠️  Fix Watsonx authentication - verify API key")
        if not gemini_ok:
            print("   ⚠️  Fix Gemini API - verify API key at https://makersuite.google.com")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
