"""
Demo: What You Can Do with Healthcare AI Governance Platform
Run this script to see examples of the platform capabilities
"""

import asyncio
from datetime import datetime
from app.core.supabase import get_supabase

def demo_1_view_current_data():
    """View what's currently in the database"""
    print("\n" + "="*60)
    print("📊 DEMO 1: Viewing Current Database Content")
    print("="*60)
    
    client = get_supabase()
    
    # Check policies
    policies = client.table('policies').select('*').execute()
    print(f"\n✅ Policies in database: {len(policies.data)}")
    for policy in policies.data:
        print(f"   - {policy['name']} ({policy['category']})")
    
    # Check decisions
    decisions = client.table('decisions').select('*').execute()
    print(f"\n✅ Decisions in database: {len(decisions.data)}")
    
    # Check reviews
    reviews = client.table('reviews').select('*').execute()
    print(f"✅ Reviews pending: {len(reviews.data)}")
    
    # Check audit logs
    audit_logs = client.table('audit_logs').select('*').execute()
    print(f"✅ Audit log entries: {len(audit_logs.data)}")


def demo_2_create_custom_policy():
    """Create a custom governance policy"""
    print("\n" + "="*60)
    print("📋 DEMO 2: Creating Custom Governance Policy")
    print("="*60)
    
    client = get_supabase()
    
    new_policy = {
        "name": "Minimum Confidence Threshold for Medical Advice",
        "description": "AI must have at least 85% confidence for medical advice outputs",
        "category": "quality",
        "rules": [
            {
                "condition": "confidence_score < 0.85",
                "action": "require_human_review",
                "severity": "high"
            }
        ],
        "applies_to_use_cases": ["medical_advice", "treatment_recommendation"],
        "hipaa_relevant": True,
        "severity": "high",
        "active": True
    }
    
    try:
        result = client.table('policies').insert(new_policy).execute()
        print(f"\n✅ Policy created successfully!")
        print(f"   ID: {result.data[0]['id']}")
        print(f"   Name: {result.data[0]['name']}")
    except Exception as e:
        print(f"\n⚠️  Error: {e}")
        print("   → Run 'fix_rls_for_dev.sql' in Supabase to enable data insertion")


def demo_3_log_ai_decision():
    """Log an AI decision with governance metrics"""
    print("\n" + "="*60)
    print("🤖 DEMO 3: Logging AI Decision with Governance Metrics")
    print("="*60)
    
    client = get_supabase()
    
    decision = {
        "prompt": "Based on patient symptoms: fever (102°F), persistent cough, fatigue - recommend treatment approach",
        "output": "Recommended treatment: 1) Rest and hydration, 2) Monitor temperature, 3) Consider COVID-19 test, 4) Consult physician if symptoms worsen",
        "model_version": "gpt-4-demo",
        "confidence_score": 0.89,
        "bias_score": 0.05,
        "risk_score": 0.25,
        "factuality_score": 0.92,
        "status": "pending",
        "risk_level": "medium",
        "use_case": "treatment_recommendation",
        "patient_id": "DEMO-P-001",
        "reasoning": "Treatment based on common respiratory infection protocols. Symptoms suggest viral infection requiring monitoring.",
        "sources": [
            {"source": "CDC Guidelines", "confidence": 0.95},
            {"source": "Mayo Clinic Database", "confidence": 0.90}
        ],
        "policy_violations": []
    }
    
    try:
        result = client.table('decisions').insert(decision).execute()
        print(f"\n✅ Decision logged successfully!")
        print(f"   ID: {result.data[0]['id']}")
        print(f"   Status: {result.data[0]['status']}")
        print(f"   Risk Level: {result.data[0]['risk_level']}")
        print(f"   Confidence: {result.data[0]['confidence_score']}")
        
        # Also create audit log
        audit = {
            "decision_id": result.data[0]['id'],
            "action": "decision_generated",
            "actor": "demo_script",
            "details": {"demo": True, "timestamp": datetime.utcnow().isoformat()},
            "success": True
        }
        client.table('audit_logs').insert(audit).execute()
        print(f"\n✅ Audit log created")
        
        return result.data[0]['id']
    except Exception as e:
        print(f"\n⚠️  Error: {e}")
        print("   → Run 'fix_rls_for_dev.sql' in Supabase to enable data insertion")
        return None


def demo_4_create_review_request():
    """Create a human review request for a decision"""
    print("\n" + "="*60)
    print("👥 DEMO 4: Creating Human Review Request")
    print("="*60)
    
    client = get_supabase()
    
    # Get a decision to review
    decisions = client.table('decisions').select('*').eq('status', 'pending').limit(1).execute()
    
    if not decisions.data:
        print("\n⚠️  No pending decisions found to review")
        return
    
    decision_id = decisions.data[0]['id']
    
    review = {
        "decision_id": decision_id,
        "priority": 3,
        "status": "pending",
        "assigned_to": "dr.smith@hospital.com"
    }
    
    try:
        result = client.table('reviews').insert(review).execute()
        print(f"\n✅ Review request created!")
        print(f"   Review ID: {result.data[0]['id']}")
        print(f"   Decision ID: {result.data[0]['decision_id']}")
        print(f"   Priority: {result.data[0]['priority']}")
        print(f"   Assigned to: {result.data[0]['assigned_to']}")
    except Exception as e:
        print(f"\n⚠️  Error: {e}")


def demo_5_analytics():
    """Show analytics and metrics"""
    print("\n" + "="*60)
    print("📈 DEMO 5: Analytics & Metrics")
    print("="*60)
    
    client = get_supabase()
    
    # Total decisions
    decisions = client.table('decisions').select('*').execute()
    total_decisions = len(decisions.data)
    
    # Decisions by risk level
    if decisions.data:
        risk_levels = {}
        for d in decisions.data:
            level = d.get('risk_level', 'unknown')
            risk_levels[level] = risk_levels.get(level, 0) + 1
        
        print(f"\n📊 Total Decisions: {total_decisions}")
        print(f"\n📊 Decisions by Risk Level:")
        for level, count in risk_levels.items():
            print(f"   {level.upper()}: {count}")
        
        # Average confidence
        avg_conf = sum(d['confidence_score'] for d in decisions.data) / len(decisions.data)
        print(f"\n📊 Average Confidence Score: {avg_conf:.2%}")
        
        # Average bias score
        avg_bias = sum(d.get('bias_score', 0) for d in decisions.data) / len(decisions.data)
        print(f"📊 Average Bias Score: {avg_bias:.2%}")
    else:
        print("\n⚠️  No decisions found yet. Run demo_3 first!")
    
    # Policy compliance
    policies = client.table('policies').select('*').execute()
    active_policies = [p for p in policies.data if p.get('active')]
    print(f"\n📊 Active Policies: {len(active_policies)}/{len(policies.data)}")
    
    # Audit trail
    audit_logs = client.table('audit_logs').select('*').execute()
    print(f"📊 Audit Log Entries: {len(audit_logs.data)}")


def demo_6_query_decisions():
    """Query and filter decisions"""
    print("\n" + "="*60)
    print("🔍 DEMO 6: Querying & Filtering Decisions")
    print("="*60)
    
    client = get_supabase()
    
    # Query high-risk decisions
    high_risk = client.table('decisions').select('*').in_('risk_level', ['high', 'critical']).execute()
    print(f"\n🔍 High & Critical Risk Decisions: {len(high_risk.data)}")
    
    # Query by confidence
    low_confidence = client.table('decisions').select('*').lt('confidence_score', 0.80).execute()
    print(f"🔍 Low Confidence Decisions (<80%): {len(low_confidence.data)}")
    
    # Query by use case
    treatment = client.table('decisions').select('*').eq('use_case', 'treatment_recommendation').execute()
    print(f"🔍 Treatment Recommendations: {len(treatment.data)}")
    
    # Recent decisions
    recent = client.table('decisions').select('*').order('created_at', desc=True).limit(5).execute()
    print(f"\n🔍 Most Recent Decisions:")
    for d in recent.data:
        print(f"   - {d['prompt'][:60]}... ({d['risk_level']}, {d['confidence_score']:.0%})")


def main():
    """Run all demos"""
    print("\n" + "="*70)
    print("🏥 HEALTHCARE AI GOVERNANCE PLATFORM - DEMO")
    print("="*70)
    print("\nThis demo shows what you can do with the platform:")
    print("✓ View database content")
    print("✓ Create governance policies")
    print("✓ Log AI decisions with metrics")
    print("✓ Request human reviews")
    print("✓ View analytics")
    print("✓ Query and filter data")
    
    try:
        # Run demos
        demo_1_view_current_data()
        demo_2_create_custom_policy()
        decision_id = demo_3_log_ai_decision()
        if decision_id:
            demo_4_create_review_request()
        demo_5_analytics()
        demo_6_query_decisions()
        
        print("\n" + "="*70)
        print("🎉 Demo Complete!")
        print("="*70)
        print("\n💡 Next Steps:")
        print("   1. View data in Supabase Dashboard:")
        print("      https://supabase.com/dashboard/project/cyrwrppngkbzgjruarpr/editor")
        print("\n   2. Explore API documentation:")
        print("      http://localhost:8000/docs")
        print("\n   3. Build your own queries using the Supabase client")
        print("\n   4. Integrate with your AI models for real governance!")
        
    except Exception as e:
        print(f"\n❌ Error running demo: {e}")
        print("\n💡 To fix:")
        print("   1. Ensure database is set up (run supabase_migration.sql)")
        print("   2. Run fix_rls_for_dev.sql to enable data insertion")
        print("   3. Check database password in .env file")


if __name__ == "__main__":
    main()
