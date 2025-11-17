# Input File Format for Batch Evaluation

## Required Format: JSON File

Create a JSON file with this exact structure:

```json
{
  "test_cases": [
    {
      "test_case_id": "unique_id_1",
      "prompt": "Your question here",
      "golden_answer": "Expected answer here",
      "persona": "financial_planner",
      "context": {},
      "metadata": {}
    }
  ]
}
```

## Field Descriptions

### Required Fields

- **`test_case_id`** (string): Unique identifier for this test case
  - Example: `"tc_001"`, `"retirement_planning_001"`, `"my_test_1"`

- **`prompt`** (string): The question or prompt to evaluate
  - Example: `"What is a Roth IRA?"`

- **`golden_answer`** (string): The expected/ideal answer
  - Should be comprehensive and accurate
  - Example: `"A Roth IRA is a retirement account that..."`

### Optional Fields

- **`persona`** (string): Persona for generating the response
  - Examples: `"financial_planner"`, `"tax_manager"`, `"accountant"`
  - If omitted, no specific persona is used

- **`context`** (object): Additional context as key-value pairs
  - Example: `{"user_income": 75000, "age": 32}`
  - Can be empty: `{}`

- **`metadata`** (object): Any additional metadata
  - Example: `{"category": "retirement", "difficulty": "basic"}`
  - Can be empty: `{}`

## Complete Example

Save this as `test_suites/my_tests.json`:

```json
{
  "test_cases": [
    {
      "test_case_id": "test_1",
      "prompt": "What is compound interest?",
      "golden_answer": "Compound interest is interest calculated on the initial principal and also on the accumulated interest from previous periods. It allows your money to grow exponentially over time because you earn interest on both your original investment and the interest that has been added to it.",
      "persona": "financial_planner",
      "context": {},
      "metadata": {
        "category": "financial_concepts",
        "difficulty": "basic"
      }
    },
    {
      "test_case_id": "test_2",
      "prompt": "I'm 30 years old and make $80,000. How much should I save for retirement?",
      "golden_answer": "For someone who is 30 years old and earning $80,000, financial experts recommend saving 15-20% of your income annually for retirement. This would be approximately $12,000-$16,000 per year. Given your age, you have about 35 years until retirement, which allows time for compound growth. Consider contributing to employer-sponsored plans like a 401(k) up to the match, then max out a Roth IRA, and contribute additional funds to your 401(k) if possible.",
      "persona": "financial_planner",
      "context": {
        "age": 30,
        "income": 80000
      },
      "metadata": {
        "category": "retirement_planning",
        "difficulty": "intermediate"
      }
    }
  ]
}
```

## How to Use Your File

### Option 1: Use the script (Easiest)
```bash
python run_custom_batch.py test_suites/my_tests.json
```

### Option 2: Use Python
```python
import requests
import json

with open('test_suites/my_tests.json', 'r') as f:
    test_suite = json.load(f)

response = requests.post(
    "http://localhost:8000/batch/evaluate",
    json={
        "test_cases": test_suite["test_cases"],
        "generate_outputs": True,
        "include_thinking": True
    }
)

result = response.json()
print(f"Batch ID: {result['batch_id']}")
```

### Option 3: Use curl
```bash
curl -X POST "http://localhost:8000/batch/evaluate" \
  -H "Content-Type: application/json" \
  -d @test_suites/my_tests.json
```

## Template File

A template file is available at: `test_suites/template_test_suite.json`

Copy it and fill in your test cases!

## Quick Start

1. Copy `test_suites/template_test_suite.json` to `test_suites/my_tests.json`
2. Edit it with your prompts and golden answers
3. Run: `python run_custom_batch.py test_suites/my_tests.json`

That's it!

