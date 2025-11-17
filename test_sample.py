"""
Sample test script for the evaluation platform.
Run this after starting the server to test the evaluation endpoint.
"""

import requests
import json

# Sample agentic output to test
sample_output = {
    "final_answer": "Based on your income of $75,000 and current tax bracket, you should contribute $6,000 to your 401(k) this year to maximize your employer match and reduce taxable income.",
    "thinking_trace": """
    Step 1: User has $75,000 annual income
    Step 2: Current 401(k) contribution limit is $22,500 for 2024
    Step 3: Employer match is typically up to 6% of salary
    Step 4: 6% of $75,000 = $4,500
    Step 5: To maximize match, contribute at least $4,500
    Step 6: Contributing $6,000 provides additional tax benefits
    Step 7: This reduces taxable income to $69,000
    """,
    "tool_calls": [
        {
            "tool_name": "calculator",
            "parameters": {"operation": "multiply", "a": 75000, "b": 0.06},
            "result": "4500"
        },
        {
            "tool_name": "tax_calculator",
            "parameters": {"income": 75000, "deduction": 6000},
            "result": "Taxable income reduced to $69,000"
        }
    ],
    "context": {
        "user_income": 75000,
        "age": 32,
        "employment_status": "full_time"
    },
    "persona": "financial_planner"
}

def test_evaluation():
    """Test the evaluation endpoint"""
    url = "http://localhost:8000/evaluate"
    
    print("Sending evaluation request...")
    print(f"Final Answer: {sample_output['final_answer'][:100]}...")
    print()
    
    try:
        response = requests.post(url, json=sample_output)
        response.raise_for_status()
        
        result = response.json()
        
        print("=" * 60)
        print("EVALUATION RESULTS")
        print("=" * 60)
        print(f"Evaluation ID: {result.get('evaluation_id')}")
        print(f"Overall Score: {result.get('overall_score', 'N/A')}")
        print()
        print("Summary:")
        print(result.get('summary', 'N/A'))
        print()
        print("Dimension Scores:")
        print("-" * 60)
        
        for score in result.get('scores', []):
            print(f"\n{score['dimension'].upper()}:")
            print(f"  Score: {score['score']}/10")
            print(f"  Criteria Satisfied: {score['criteria_satisfied']}")
            if score.get('flags'):
                print(f"  Flags: {', '.join(score['flags'])}")
            print(f"  Explanation: {score['explanation'][:200]}...")
        
        print()
        print("=" * 60)
        
        # Save to file
        with open('test_result.json', 'w') as f:
            json.dump(result, f, indent=2)
        print("Full results saved to test_result.json")
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to server. Make sure the server is running on http://localhost:8000")
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_evaluation()

