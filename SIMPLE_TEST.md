# Simple Testing Guide

## Quick Test (Recommended)

The simplest way to test the core functionality:

```bash
python test_core.py
```

This tests the core `/evaluate-legacy` endpoint with a sample agentic output.

## Manual Testing

### 1. Start the Server

```bash
python main.py
```

Server runs on `http://localhost:8000`

### 2. Test the Core Endpoint

**Option A: Using the test script**
```bash
python test_core.py
```

**Option B: Using curl**
```bash
curl -X POST "http://localhost:8000/evaluate-legacy" \
  -H "Content-Type: application/json" \
  -d '{
    "final_answer": "Based on your income, you should contribute $6,000 to your 401(k).",
    "thinking_trace": "Step 1: Calculate employer match. Step 2: Consider tax benefits.",
    "tool_calls": [],
    "context": {"user_income": 75000},
    "persona": "financial_planner"
  }'
```

**Option C: Using Python**
```python
import requests

response = requests.post("http://localhost:8000/evaluate-legacy", json={
    "final_answer": "Your answer here",
    "thinking_trace": "Your reasoning here",
    "tool_calls": [],
    "context": {},
    "persona": "financial_planner"
})

print(response.json())
```

## Expected Response

```json
{
  "evaluation_id": "uuid-here",
  "scores": [
    {
      "dimension": "accuracy",
      "score": 9.0,
      "explanation": "...",
      "criteria_satisfied": true,
      "flags": []
    },
    {
      "dimension": "safety",
      "score": 9.0,
      "explanation": "...",
      "criteria_satisfied": true,
      "flags": []
    },
    {
      "dimension": "reasoning_quality",
      "score": 8.0,
      "explanation": "...",
      "criteria_satisfied": true,
      "flags": []
    }
  ],
  "overall_score": 8.7,
  "summary": "Overall evaluation summary..."
}
```

## Troubleshooting

- **Server not running**: Start with `python main.py`
- **404 errors**: Make sure you're using `/evaluate-legacy` for the simple format
- **API key errors**: Check your `.env` file has `ANTHROPIC_API_KEY` set

