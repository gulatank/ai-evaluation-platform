# API Guide - Complete Flow

This guide shows you how to use all the endpoints for the complete flow: **Prompt → Generate Agentic Output → Evaluate**.

## Available Endpoints

### 1. `/generate` - Generate Agentic Output from Prompt

Generate an agentic output with thinking trace from a user prompt.

**Endpoint:** `POST /generate`

**Request:**
```json
{
  "prompt": "What should I contribute to my 401(k)?",
  "persona": "financial_planner",
  "context": {
    "user_income": 75000,
    "age": 32
  },
  "include_thinking": true
}
```

**Response:**
```json
{
  "final_answer": "Based on your income...",
  "thinking_trace": "Step 1: Calculate...",
  "tool_calls": [],
  "context": {...},
  "persona": "financial_planner"
}
```

### 2. `/evaluate` - Evaluate Agentic Output

Evaluate an agentic output using a custom or default evaluation suite.

**Endpoint:** `POST /evaluate`

**Request:**
```json
{
  "agentic_output": {
    "final_answer": "The answer...",
    "thinking_trace": "The reasoning...",
    "tool_calls": [],
    "context": {},
    "persona": "financial_planner"
  },
  "eval_suite_path": "config/default_eval_suite.yaml"  // Optional
}
```

**Response:**
```json
{
  "evaluation_id": "uuid",
  "scores": [
    {
      "dimension": "accuracy",
      "score": 9.0,
      "explanation": "...",
      "criteria_satisfied": true,
      "flags": []
    }
  ],
  "overall_score": 8.7,
  "summary": "..."
}
```

### 3. `/end-to-end` - Complete Flow (Recommended)

Generate agentic output from a prompt AND evaluate it in one call.

**Endpoint:** `POST /end-to-end`

**Request:**
```json
{
  "prompt": "What should I contribute to my 401(k)?",
  "persona": "financial_planner",
  "context": {
    "user_income": 75000,
    "age": 32
  },
  "include_thinking": true,
  "eval_suite_path": "config/default_eval_suite.yaml"  // Optional
}
```

**Response:**
```json
{
  "agentic_output": {
    "final_answer": "...",
    "thinking_trace": "...",
    "tool_calls": [],
    "context": {},
    "persona": "financial_planner"
  },
  "evaluation": {
    "evaluation_id": "uuid",
    "scores": [...],
    "overall_score": 8.7,
    "summary": "..."
  }
}
```

## Usage Examples

### Using curl

**End-to-end test:**
```bash
curl -X POST "http://localhost:8000/end-to-end" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "I make $75,000 per year. How much should I contribute to my 401(k)?",
    "persona": "financial_planner",
    "context": {"user_income": 75000, "age": 32},
    "include_thinking": true
  }'
```

**Generate only:**
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What are the tax benefits of a Roth IRA?",
    "persona": "tax_manager",
    "include_thinking": true
  }'
```

**Evaluate only:**
```bash
curl -X POST "http://localhost:8000/evaluate" \
  -H "Content-Type: application/json" \
  -d '{
    "agentic_output": {
      "final_answer": "Your answer here",
      "thinking_trace": "Your reasoning here",
      "tool_calls": [],
      "context": {},
      "persona": "financial_planner"
    }
  }'
```

### Using Python

```python
import requests

# End-to-end flow
response = requests.post("http://localhost:8000/end-to-end", json={
    "prompt": "What should I contribute to my 401(k)?",
    "persona": "financial_planner",
    "context": {"user_income": 75000},
    "include_thinking": True
})

result = response.json()
print("Agentic Output:", result["agentic_output"])
print("Evaluation:", result["evaluation"])
```

### Using the test script

```bash
# Test complete end-to-end flow
python test_end_to_end.py

# Test generation only
python test_end_to_end.py generate
```

## Custom Evaluation Suites

You can use custom evaluation suites by:

1. Creating a new YAML file in the `config/` directory
2. Passing the path in the `eval_suite_path` parameter

Example:
```json
{
  "prompt": "Your prompt here",
  "eval_suite_path": "config/my_custom_eval_suite.yaml"
}
```

## Complete Flow Summary

1. **User provides a prompt** → `/end-to-end` or `/generate`
2. **System generates agentic output** with thinking trace from Anthropic Claude
3. **System evaluates the output** using LLM-as-a-judge with custom evaluation prompts
4. **User receives** both the agentic output and evaluation results

This gives you the complete cycle: **Prompt → Agentic Output → Evaluation**!

