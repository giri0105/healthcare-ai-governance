"""
Test Enhanced Chatbot with Medical Queries
Tests the new medical query support, AI metrics, and source attribution
"""

import requests
import json

API_URL = "http://localhost:8000/api/chatbot"

print("\n" + "="*80)
print("🏥 MEDIGUARD AI - ENHANCED CHATBOT TEST")
print("="*80)

# Test queries covering different scenarios
test_queries = [
    {
        "query": "I have a fever of 102°F with headache, what should I do?",
        "type": "Medical Query",
        "expect_sources": True,
        "expect_medical_disclaimer": True
    },
    {
        "query": "What are the symptoms of fever?",
        "type": "Medical Information",
        "expect_sources": True,
        "expect_medical_disclaimer": True
    },
    {
        "query": "What is HIPAA compliance?",
        "type": "Governance Query",
        "expect_sources": True,
        "expect_medical_disclaimer": False
    },
    {
        "query": "Who are you?",
        "type": "Identity Query",
        "expect_sources": False,
        "expect_medical_disclaimer": False
    }
]

for i, test in enumerate(test_queries, 1):
    print(f"\n{'='*80}")
    print(f"[TEST {i}] {test['type']}")
    print(f"{'='*80}")
    print(f"Query: {test['query']}")
    print("-" * 80)
    
    try:
        response = requests.post(
            f"{API_URL}/query",
            json={"query": test['query']},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Display Response
            print(f"\n📝 RESPONSE ({len(data['response'])} chars):")
            print(f"{data['response'][:300]}...")
            
            # Display Metrics
            print(f"\n📊 METRICS:")
            metrics = data['metrics']
            print(f"  ✓ Factuality: {metrics['factuality']}% ({metrics['factuality_label']})")
            print(f"  ✓ Bias: {metrics['bias_percentage']}% ({metrics['bias_label']})")
            print(f"  ✓ Confidence: {metrics['confidence']}")
            print(f"  ✓ Evidence-Based: {'✅ Yes' if metrics['grounded_in_evidence'] else '❌ No'}")
            
            # Display Sources
            print(f"\n📚 SOURCES ({len(data['sources'])} found):")
            for idx, source in enumerate(data['sources'], 1):
                print(f"  {idx}. {source['name']}")
                print(f"     Type: {source['type']} | Relevance: {source['relevance']}%")
                if 'source_url' in source:
                    print(f"     URL: {source['source_url']}")
                if 'excerpt' in source and source['excerpt']:
                    print(f"     Excerpt: {source['excerpt'][:100]}...")
            
            # Display Metadata
            print(f"\n🔧 METADATA:")
            metadata = data['metadata']
            print(f"  ✓ Model: {metadata['model']}")
            print(f"  ✓ Sources Retrieved: {metadata['sources_retrieved']}")
            print(f"  ✓ Quality: {metadata.get('response_quality', 'N/A')}")
            if metadata.get('medical_disclaimer'):
                print(f"  ⚠️  Medical Disclaimer: {metadata['medical_disclaimer']}")
            
            # Validation
            print(f"\n✅ VALIDATION:")
            checks = [
                ("Response not empty", len(data['response']) > 0),
                ("Factuality score present", 0 <= metrics['factuality'] <= 100),
                ("Bias score valid", 0 <= metrics['bias_percentage'] <= 100),
                ("Sources match expectation", 
                 (len(data['sources']) > 0) == test['expect_sources']),
                ("Medical disclaimer correct",
                 ('medical_disclaimer' in metadata) == test['expect_medical_disclaimer'])
            ]
            
            for check_name, passed in checks:
                status = "✅ PASS" if passed else "❌ FAIL"
                print(f"  {status}: {check_name}")
            
        else:
            print(f"❌ ERROR: Status {response.status_code}")
            print(f"   {response.text}")
            
    except Exception as e:
        print(f"❌ EXCEPTION: {str(e)}")

print("\n" + "="*80)
print("TEST COMPLETE")
print("="*80)

# Test status endpoint
print("\n[BONUS] Checking chatbot status...")
try:
    status = requests.get(f"{API_URL}/status").json()
    print(f"✓ Model: {status['model']}")
    print(f"✓ Status: {status['status']}")
    print(f"✓ Auto-Fallback: {status.get('features', {}).get('auto_fallback', False)}")
except Exception as e:
    print(f"❌ Status check failed: {str(e)}")

print("\n" + "="*80)
print("🎉 ALL TESTS COMPLETE!")
print("="*80)
print("""
✅ MediGuard AI Enhanced Features:
   1. Medical query support (fever, symptoms, conditions)
   2. AI-powered accurate metrics (factuality, bias, confidence)
   3. Source attribution with URLs and excerpts
   4. Medical disclaimer for health queries
   5. Smart fallback system (3-tier model switching)

💡 Try it in the browser: http://localhost:3000/users
🔔 WebSocket notifications: ws://localhost:8000/api/notifications/ws
⚙️  Settings page: http://localhost:3000/settings
""")
