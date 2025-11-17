"""
Simple test script - tests the complete flow in one go
"""
import requests
import json

print("=" * 60)
print("SIMPLE TEST: Prompt → Generate → Evaluate")
print("=" * 60)

# Step 1: Send a simple prompt
prompt = "I make $75,000 per year. How much should I contribute to my 401(k)?"
print(f"\n1️⃣  PROMPT: {prompt}")

# Step 2: Call the end-to-end endpoint
print("\n2️⃣  Calling API...")
try:
    response = requests.post(
        "http://localhost:8000/end-to-end",
        json={
            "prompt": prompt,
            "persona": "financial_planner",
            "include_thinking": True
        },
        timeout=120
    )
    
    if response.status_code != 200:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        exit(1)
    
    result = response.json()
    
    # Step 3: Show results
    print("\n3️⃣  RESULTS:")
    print("-" * 60)
    
    # Show generated output
    agentic = result.get("agentic_output", {})
    print("\n📝 GENERATED ANSWER:")
    print(f"   {agentic.get('final_answer', 'N/A')[:200]}...")
    
    if agentic.get('thinking_trace'):
        print(f"\n💭 THINKING TRACE:")
        print(f"   {agentic.get('thinking_trace', 'N/A')[:200]}...")
    
    # Show evaluation
    eval_result = result.get("evaluation", {})
    print(f"\n📊 EVALUATION SCORES:")
    print(f"   Overall: {eval_result.get('overall_score', 'N/A')}/10")
    
    for score in eval_result.get('scores', []):
        print(f"   - {score['dimension']}: {score['score']}/10")
    
    print(f"\n📋 SUMMARY:")
    print(f"   {eval_result.get('summary', 'N/A')[:150]}...")
    
    print("\n" + "=" * 60)
    print("✅ TEST COMPLETE!")
    print("=" * 60)
    
except requests.exceptions.ConnectionError:
    print("\n❌ ERROR: Server not running!")
    print("   Start it with: python main.py")
except Exception as e:
    print(f"\n❌ ERROR: {e}")

