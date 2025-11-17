"""
Test script for the complete end-to-end flow:
Prompt -> Generate Agentic Output -> Evaluate
"""

import requests
import json

def test_end_to_end():
    """Test the complete flow"""
    url = "http://localhost:8000/end-to-end"
    
    test_request = {
        "prompt": "I make $75,000 per year. How much should I contribute to my 401(k) this year?",
        "persona": "financial_planner",
        "context": {
            "user_income": 75000,
            "age": 32,
            "employment_status": "full_time"
        },
        "include_thinking": True
    }
    
    print("=" * 70)
    print("END-TO-END TEST: Prompt -> Generate -> Evaluate")
    print("=" * 70)
    print(f"\n📝 PROMPT:")
    print(f"   {test_request['prompt']}")
    print(f"\n👤 PERSONA: {test_request['persona']}")
    print(f"📊 CONTEXT: {test_request['context']}")
    print("\n🔄 Processing...\n")
    
    try:
        response = requests.post(url, json=test_request, timeout=120)
        response.raise_for_status()
        
        result = response.json()
        
        # Display agentic output
        agentic = result.get("agentic_output", {})
        print("=" * 70)
        print("🤖 GENERATED AGENTIC OUTPUT")
        print("=" * 70)
        print(f"\n💭 Thinking Trace:")
        print(f"   {agentic.get('thinking_trace', 'N/A')[:200]}...")
        print(f"\n✅ Final Answer:")
        print(f"   {agentic.get('final_answer', 'N/A')[:200]}...")
        print(f"\n🔧 Tool Calls: {len(agentic.get('tool_calls', []))}")
        print(f"👤 Persona: {agentic.get('persona', 'N/A')}")
        
        # Display evaluation
        eval_result = result.get("evaluation", {})
        print("\n" + "=" * 70)
        print("📊 EVALUATION RESULTS")
        print("=" * 70)
        print(f"Evaluation ID: {eval_result.get('evaluation_id', 'N/A')}")
        print(f"Overall Score: {eval_result.get('overall_score', 'N/A')}/10")
        print(f"\nSummary: {eval_result.get('summary', 'N/A')[:150]}...")
        print("\nDimension Scores:")
        print("-" * 70)
        
        for score in eval_result.get('scores', []):
            print(f"\n✅ {score['dimension'].upper()}:")
            print(f"   Score: {score['score']}/10")
            print(f"   Criteria Satisfied: {'✓' if score['criteria_satisfied'] else '✗'}")
            if score.get('flags'):
                print(f"   Flags: {', '.join(score['flags'])}")
            print(f"   Explanation: {score['explanation'][:150]}...")
        
        print("\n" + "=" * 70)
        print("✅ End-to-end test completed successfully!")
        print("=" * 70)
        
        # Save to file
        with open('end_to_end_result.json', 'w') as f:
            json.dump(result, f, indent=2)
        print("\nFull results saved to end_to_end_result.json")
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to server. Make sure the server is running on http://localhost:8000")
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP Error: {e}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")


def test_generate_only():
    """Test just the generation step"""
    url = "http://localhost:8000/generate"
    
    test_request = {
        "prompt": "What are the tax implications of contributing to a Roth IRA?",
        "persona": "tax_manager",
        "include_thinking": True
    }
    
    print("=" * 70)
    print("TEST: Generate Agentic Output Only")
    print("=" * 70)
    print(f"\n📝 PROMPT: {test_request['prompt']}")
    print("\n🔄 Generating...\n")
    
    try:
        response = requests.post(url, json=test_request, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        
        print("=" * 70)
        print("🤖 GENERATED OUTPUT")
        print("=" * 70)
        print(f"\n💭 Thinking Trace:")
        print(f"   {result.get('thinking_trace', 'N/A')}")
        print(f"\n✅ Final Answer:")
        print(f"   {result.get('final_answer', 'N/A')}")
        
        print("\n" + "=" * 70)
        print("✅ Generation test completed!")
        print("=" * 70)
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "generate":
        test_generate_only()
    else:
        test_end_to_end()

