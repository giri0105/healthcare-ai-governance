"""
Test script to verify IBM Watsonx.governance API integration
"""

import asyncio
import httpx
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

API_KEY = os.getenv("WATSONX_GOVERNANCE_API_KEY")
BASE_URL = os.getenv("WATSONX_GOVERNANCE_URL", "https://api.dataplatform.cloud.ibm.com")


async def test_watsonx_connection():
    """Test the Watsonx.governance API connection"""
    
    print("=" * 70)
    print("IBM Watsonx.governance API Connection Test")
    print("=" * 70)
    print()
    
    # Check 1: API Key Configuration
    print("1. Checking API Key Configuration...")
    if not API_KEY:
        print("   ❌ WATSONX_GOVERNANCE_API_KEY not found in .env")
        return
    
    print(f"   ✅ API Key configured: {API_KEY[:20]}...{API_KEY[-10:]}")
    print(f"   ✅ Base URL: {BASE_URL}")
    print()
    
    # Check 2: Test Authentication - Try IAM token endpoint
    print("2. Testing IBM Cloud Authentication...")
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # IBM Cloud IAM token endpoint
            iam_url = "https://iam.cloud.ibm.com/identity/token"
            iam_data = {
                "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                "apikey": API_KEY
            }
            iam_headers = {
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json"
            }
            
            response = await client.post(
                iam_url,
                data=iam_data,
                headers=iam_headers
            )
            
            if response.status_code == 200:
                token_data = response.json()
                access_token = token_data.get("access_token")
                print(f"   ✅ Authentication successful!")
                print(f"   ✅ Access token obtained (expires in {token_data.get('expires_in')} seconds)")
                print()
                
                # Check 3: Test Watsonx.governance endpoints
                await test_governance_endpoints(access_token)
                
            else:
                print(f"   ❌ Authentication failed: {response.status_code}")
                print(f"   Response: {response.text[:500]}")
                print()
                print("   Possible issues:")
                print("   - Invalid API key")
                print("   - API key doesn't have required permissions")
                print("   - Network connectivity issues")
                
    except Exception as e:
        print(f"   ❌ Error during authentication: {str(e)}")
        print()


async def test_governance_endpoints(access_token: str):
    """Test various Watsonx.governance endpoints"""
    
    print("3. Testing Watsonx.governance Endpoints...")
    print()
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Test endpoints to try
    test_endpoints = [
        # AI Governance endpoints
        ("GET", f"{BASE_URL}/v2/ai_governance/assets", "List AI Assets"),
        ("GET", f"{BASE_URL}/v2/governance/audit_logs", "List Audit Logs"),
        
        # Alternative endpoints
        ("GET", f"{BASE_URL}/v3/ai_governance/assets", "List AI Assets (v3)"),
        ("GET", f"{BASE_URL}/v4/projects", "List Projects"),
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for method, url, description in test_endpoints:
            try:
                print(f"   Testing: {description}")
                print(f"   URL: {url}")
                
                response = await client.request(method, url, headers=headers)
                
                if response.status_code == 200:
                    print(f"   ✅ Success! Status: {response.status_code}")
                    data = response.json()
                    print(f"   Response preview: {str(data)[:200]}...")
                elif response.status_code == 404:
                    print(f"   ⚠️  Endpoint not found (404) - may not be available in your plan")
                elif response.status_code == 403:
                    print(f"   ⚠️  Access forbidden (403) - check API key permissions")
                else:
                    print(f"   ⚠️  Status: {response.status_code}")
                    print(f"   Response: {response.text[:300]}")
                
                print()
                
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
                print()
    
    # Test 4: Try to create a test audit log
    await test_audit_log_creation(access_token)


async def test_audit_log_creation(access_token: str):
    """Test creating an audit log entry"""
    
    print("4. Testing Audit Log Creation...")
    print()
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    test_payload = {
        "event_type": "test_event",
        "timestamp": datetime.utcnow().isoformat(),
        "actor": "test_user",
        "resource_type": "ai_decision",
        "status": "success",
        "details": {
            "test": True,
            "message": "Testing Watsonx.governance integration"
        }
    }
    
    # Try different endpoint patterns
    audit_endpoints = [
        f"{BASE_URL}/v2/governance/audit_logs",
        f"{BASE_URL}/v3/governance/audit_logs",
        f"{BASE_URL}/v2/audit_logs",
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for endpoint in audit_endpoints:
            try:
                print(f"   Trying: {endpoint}")
                response = await client.post(
                    endpoint,
                    headers=headers,
                    json=test_payload
                )
                
                if response.status_code in [200, 201]:
                    print(f"   ✅ Audit log created successfully!")
                    print(f"   Response: {response.json()}")
                    return
                else:
                    print(f"   Status: {response.status_code}")
                    print(f"   Response: {response.text[:300]}")
                print()
                
            except Exception as e:
                print(f"   Error: {str(e)}")
                print()
    
    print("   ⚠️  Could not create audit log with any endpoint")
    print()


async def test_alternative_approach():
    """Test using the service directly"""
    print("5. Testing via WatsonxGovernanceService...")
    print()
    
    try:
        from app.services.watsonx_governance import WatsonxGovernanceService
        from uuid import uuid4
        
        service = WatsonxGovernanceService()
        
        # Try to log a test audit event
        log_id = await service.log_audit_event(
            decision_id=uuid4(),
            action="TEST_CONNECTION",
            actor="test_user",
            details={"test": True, "message": "Testing Watsonx integration"},
            success=True
        )
        
        if log_id:
            print(f"   ✅ Successfully logged audit event!")
            print(f"   Watsonx Log ID: {log_id}")
        else:
            print(f"   ⚠️  Audit logging returned None (check logs above)")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    print()


def print_recommendations():
    """Print recommendations based on test results"""
    print("=" * 70)
    print("Recommendations:")
    print("=" * 70)
    print()
    print("If authentication failed:")
    print("  • Verify your Watsonx API key is correct")
    print("  • Check if the API key has expired")
    print("  • Ensure the API key has governance permissions")
    print()
    print("If endpoints return 404:")
    print("  • Watsonx.governance may require a different endpoint structure")
    print("  • You may need to create a Watsonx.governance project first")
    print("  • Contact IBM support for correct API endpoint documentation")
    print()
    print("Alternative approach:")
    print("  • The platform can work without Watsonx.governance")
    print("  • Local audit logs are stored in your Supabase database")
    print("  • Set USE_WATSONX_AUDIT=false in .env to disable Watsonx logging")
    print()


if __name__ == "__main__":
    asyncio.run(test_watsonx_connection())
    asyncio.run(test_alternative_approach())
    print_recommendations()
