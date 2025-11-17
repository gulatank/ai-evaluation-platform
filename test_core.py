"""
Simple test for the core /evaluate endpoint as per the plan
"""
import requests
import json

print("=" * 60)
print("TESTING CORE /evaluate ENDPOINT")
print("=" * 60)

# Sample agentic output (as per plan spec)
agentic_output = {
    "final_answer": "Based on your income of $75,000, you should contribute $6,000 to your 401(k) this year to maximize your employer match and reduce taxable income.",
    "thinking_trace": "Step 1: User has $75,000 annual income. Step 2: Employer match is typically 6% of salary. Step 3: 6% of $75,000 = $4,500. Step 4: Contributing $6,000 provides additional tax benefits.",
    "tool_calls": [
        {
            "tool_name": "calculator",
            "parameters": {"operation": "multiply", "a": 75000, "b": 0.06},
            "result": "4500"
        }
    ],
    "context": {
        "user_income": 75000,
        "age": 32
    },
    "persona": "financial_planner"
}

print("\n📥 Sending agentic output to /evaluate...")
print(f"   Final Answer: {agentic_output['final_answer'][:60]}...")

try:
    # Use the legacy endpoint which matches the plan spec
    response = requests.post(
        "http://localhost:8000/evaluate-legacy",
        json=agentic_output,
        timeout=60
    )
    
    if response.status_code != 200:
        print(f"\n❌ Error {response.status_code}:")
        print(response.text)
        exit(1)
    
    result = response.json()
    
    print("\n✅ EVALUATION RESULTS:")
    print("-" * 60)
    print(f"Evaluation ID: {result.get('evaluation_id', 'N/A')}")
    print(f"Overall Score: {result.get('overall_score', 'N/A')}/10")
    print(f"\nSummary: {result.get('summary', 'N/A')[:150]}...")
    
    print("\n📊 Dimension Scores:")
    for score in result.get('scores', []):
        status = "✓" if score.get('criteria_satisfied') else "✗"
        print(f"   {status} {score['dimension']}: {score['score']}/10")
        if score.get('flags'):
            print(f"      Flags: {', '.join(score['flags'])}")
    
    print("\n" + "=" * 60)
    print("✅ TEST PASSED!")
    print("=" * 60)
    
except requests.exceptions.ConnectionError:
    print("\n❌ ERROR: Server not running!")
    print("   Start it with: python main.py")
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

