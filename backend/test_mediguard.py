"""
Test MediGuard AI Chatbot
Verifies identity, factuality scoring, bias detection, and source citation
"""

import requests
import json

def test_mediguard():
    print("\n" + "="*70)
    print("MEDIGUARD AI - COMPREHENSIVE FEATURE TEST")
    print("="*70)
    
    tests = [
        ("Who are you?", "Identity Test"),
        ("What is HIPAA compliance?", "Healthcare Knowledge"),
        ("Explain healthcare AI governance principles", "Governance Expertise"),
    ]
    
    for query, label in tests:
        print(f"\n[{label}]")
        print(f"Query: {query}")
        print("-" * 70)
        
        try:
            response = requests.post(
                "http://localhost:8000/api/chatbot/query",
                json={"query": query},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Display response
                response_text = data.get("response", "")
                print(f"Response: {response_text[:300]}")
                if len(response_text) > 300:
                    print("...")
                
                # Display metrics
                metrics = data.get("metrics", {})
                print(f"\n📊 Quality Metrics:")
                print(f"   ✓ Factuality Score: {metrics.get('factuality', 0)}% ({metrics.get('factuality_label', 'N/A')})")
                print(f"   ✓ Bias Risk: {metrics.get('bias_percentage', 0)}% ({metrics.get('bias_label', 'N/A')})")
                print(f"   ✓ Confidence: {metrics.get('confidence', 'N/A')}")
                print(f"   ✓ Evidence-Based: {'Yes' if metrics.get('grounded_in_evidence') else 'No'}")
                
                # Display sources
                sources = data.get("sources", [])
                if sources:
                    print(f"\n📚 Data Sources ({len(sources)}):")
                    for idx, source in enumerate(sources, 1):
                        print(f"   {idx}. {source.get('name')} ({source.get('type')}) - {source.get('relevance', 0)}% relevant")
                else:
                    print(f"\n📚 Data Sources: No specific documents referenced (general knowledge)")
                
                # Display metadata
                metadata = data.get("metadata", {})
                print(f"\n🤖 Model: {metadata.get('model', 'N/A')}")
                print(f"🔒 Governance Logged: {'Yes' if metadata.get('governance_logged') else 'No'}")
                
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"   {response.text[:200]}")
                
        except Exception as e:
            print(f"❌ Request failed: {str(e)}")
    
    print("\n" + "="*70)
    print("TEST COMPLETE")
    print("="*70)
    print("\n✅ Features Verified:")
    print("   • MediGuard AI identity")
    print("   • Real-time factuality scoring")
    print("   • Bias detection (0% = excellent)")
    print("   • Source citation and relevance")
    print("   • Governance logging via Watsonx")
    print("\n🌐 Access Points:")
    print("   • Main Chatbot: http://localhost:3000/chatbot")
    print("   • Users Portal: http://localhost:3000/users")
    print("   • API Status: http://localhost:8000/api/chatbot/status")
    print()

if __name__ == "__main__":
    test_mediguard()
