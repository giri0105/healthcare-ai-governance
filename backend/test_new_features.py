"""
Quick test script for the 3 new features
"""
import asyncio
import httpx

async def test_features():
    """Test all new endpoints"""
    base_url = "http://localhost:8000"
    
    print("=" * 70)
    print("🔍 Testing New Features")
    print("=" * 70)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        
        # Test 1: Policies endpoint
        print("\n1️⃣ Testing Policies API...")
        try:
            response = await client.get(f"{base_url}/api/policies")
            if response.status_code == 200:
                policies = response.json()
                print(f"   ✅ Policies API working - {len(policies)} policies found")
            else:
                print(f"   ⚠️  Status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Test 2: Notifications endpoint
        print("\n2️⃣ Testing Notifications API...")
        try:
            response = await client.get(f"{base_url}/api/notifications")
            if response.status_code == 200:
                notifications = response.json()
                print(f"   ✅ Notifications API working - {len(notifications)} notifications")
            else:
                print(f"   ⚠️  Status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Test 3: Notification count
        print("\n3️⃣ Testing Notification Count...")
        try:
            response = await client.get(f"{base_url}/api/notifications/count")
            if response.status_code == 200:
                count_data = response.json()
                print(f"   ✅ Count API working - {count_data.get('total', 0)} total pending")
            else:
                print(f"   ⚠️  Status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Test 4: Chatbot status
        print("\n4️⃣ Testing Chatbot Status...")
        try:
            response = await client.get(f"{base_url}/api/chatbot/status")
            if response.status_code == 200:
                status = response.json()
                gemini_configured = status.get("gemini_configured", False)
                print(f"   ✅ Chatbot API working")
                print(f"   📝 Gemini configured: {gemini_configured}")
                if not gemini_configured:
                    print("   💡 Add GEMINI_API_KEY to .env to enable Gemini")
            else:
                print(f"   ⚠️  Status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Test 5: API docs
        print("\n5️⃣ Testing API Documentation...")
        try:
            response = await client.get(f"{base_url}/api/docs")
            if response.status_code == 200:
                print(f"   ✅ API docs available at {base_url}/api/docs")
            else:
                print(f"   ⚠️  Status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    print("\n" + "=" * 70)
    print("✨ Test Complete!")
    print("=" * 70)
    print("\n📌 Next Steps:")
    print("   1. Visit http://localhost:3000 to see the frontend")
    print("   2. Click 'New Policy' button to upload a policy document")
    print("   3. Check notification bell in header for pending items")
    print("   4. Navigate to 'AI Chatbot' from sidebar to chat with Gemini")
    print("\n💡 Important:")
    print("   - Add GEMINI_API_KEY to backend/.env for chatbot functionality")
    print("   - Run fix_rls_for_dev.sql in Supabase to enable data insertion")
    print("\n")

if __name__ == "__main__":
    asyncio.run(test_features())
