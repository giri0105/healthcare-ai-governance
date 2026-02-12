"""
Setup Verification Script
Tests database connection, Supabase, and Watsonx.governance integration
"""

import asyncio
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings
from app.core.supabase import get_supabase
from app.services.watsonx_governance import watsonx_governance


async def verify_supabase():
    """Verify Supabase connection"""
    print("\n=== Testing Supabase Connection ===")
    try:
        client = get_supabase()
        
        # Test connection by querying policies table
        response = client.table('policies').select('*').limit(5).execute()
        
        print(f"✅ Successfully connected to Supabase")
        print(f"✅ Found {len(response.data)} policies in database")
        
        if response.data:
            print(f"   Sample policy: {response.data[0].get('name', 'N/A')}")
        
        return True
    except Exception as e:
        print(f"❌ Supabase connection failed: {str(e)}")
        return False


async def verify_watsonx_governance():
    """Verify Watsonx.governance integration"""
    print("\n=== Testing Watsonx.governance Integration ===")
    
    if not settings.WATSONX_GOVERNANCE_API_KEY:
        print("⚠️  Watsonx.governance API key not configured")
        return False
    
    try:
        # Test audit logging
        print("Testing audit logging...")
        log_id = await watsonx_governance.log_audit_event(
            decision_id=None,
            action="system_test",
            actor="setup_verification_script",
            details={
                "test": True,
                "timestamp": datetime.utcnow().isoformat(),
                "message": "Setup verification test"
            },
            success=True
        )
        
        if log_id:
            print(f"✅ Audit logging successful (Log ID: {log_id})")
        else:
            print("⚠️  Audit logging returned None (may be disabled or API unavailable)")
        
        return True
    except Exception as e:
        print(f"❌ Watsonx.governance test failed: {str(e)}")
        return False


async def verify_database_tables():
    """Verify all required tables exist"""
    print("\n=== Verifying Database Tables ===")
    
    required_tables = [
        'decisions',
        'policies',
        'audit_logs',
        'reviews',
        'documents',
        'agent_executions'
    ]
    
    try:
        client = get_supabase()
        all_exist = True
        
        for table in required_tables:
            try:
                # Try to query the table
                response = client.table(table).select('id').limit(1).execute()
                print(f"✅ Table '{table}' exists")
            except Exception as e:
                print(f"❌ Table '{table}' not found or error: {str(e)}")
                all_exist = False
        
        return all_exist
    except Exception as e:
        print(f"❌ Database verification failed: {str(e)}")
        return False


async def verify_environment():
    """Verify environment configuration"""
    print("\n=== Verifying Environment Configuration ===")
    
    checks = {
        "Supabase URL": bool(settings.SUPABASE_URL),
        "Supabase Anon Key": bool(settings.SUPABASE_ANON_KEY),
        "Database URL": bool(settings.DATABASE_URL),
        "Watsonx.governance API Key": bool(settings.WATSONX_GOVERNANCE_API_KEY),
        "Watsonx Audit Enabled": settings.USE_WATSONX_AUDIT,
        "Watsonx Decision Governance Enabled": settings.USE_WATSONX_DECISION_GOVERNANCE,
        "HIPAA Compliance Mode": settings.HIPAA_COMPLIANCE_MODE,
    }
    
    all_good = True
    for check, status in checks.items():
        symbol = "✅" if status else "❌"
        print(f"{symbol} {check}: {status}")
        if not status:
            all_good = False
    
    return all_good


async def create_test_data():
    """Create a test decision to verify full workflow"""
    print("\n=== Creating Test Data ===")
    
    try:
        client = get_supabase()
        
        # Create a test decision
        test_decision = {
            "prompt": "Test prompt for verification",
            "output": "Test output for verification",
            "model_version": "test-model-v1",
            "confidence_score": 0.95,
            "bias_score": 0.05,
            "risk_score": 0.10,
            "factuality_score": 0.90,
            "status": "pending",
            "risk_level": "low",
            "use_case": "test_verification",
            "sources": [],
            "reasoning": "This is a test decision created during setup verification",
            "policy_violations": []
        }
        
        response = client.table('decisions').insert(test_decision).execute()
        
        if response.data:
            decision_id = response.data[0]['id']
            print(f"✅ Test decision created (ID: {decision_id})")
            
            # Create corresponding audit log
            audit_log = {
                "decision_id": decision_id,
                "action": "decision_generated",
                "actor": "setup_verification_script",
                "details": {"test": True, "source": "verification_script"},
                "success": True
            }
            
            audit_response = client.table('audit_logs').insert(audit_log).execute()
            
            if audit_response.data:
                print(f"✅ Test audit log created")
            
            return True
        else:
            print("❌ Failed to create test decision")
            return False
            
    except Exception as e:
        print(f"❌ Test data creation failed: {str(e)}")
        return False


async def main():
    """Run all verification checks"""
    print("=" * 60)
    print("Healthcare AI Governance Platform - Setup Verification")
    print("=" * 60)
    
    results = {
        "Environment Configuration": await verify_environment(),
        "Database Tables": await verify_database_tables(),
        "Supabase Connection": await verify_supabase(),
        "Watsonx.governance Integration": await verify_watsonx_governance(),
        "Test Data Creation": await create_test_data()
    }
    
    print("\n" + "=" * 60)
    print("Verification Summary")
    print("=" * 60)
    
    for check, passed in results.items():
        symbol = "✅" if passed else "❌"
        print(f"{symbol} {check}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 All checks passed! Your setup is complete.")
        print("\nNext steps:")
        print("1. Start the backend server: uvicorn app.main:app --reload")
        print("2. Visit http://localhost:8000/docs for API documentation")
        print("3. Check Supabase dashboard for your data")
    else:
        print("\n⚠️  Some checks failed. Please review the errors above.")
        print("\nTroubleshooting:")
        print("1. Ensure .env file has correct credentials")
        print("2. Run supabase_migration.sql in Supabase SQL Editor")
        print("3. Check that all required packages are installed")
    
    print("=" * 60)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nVerification interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Verification failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
