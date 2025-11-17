# Quick Start Guide

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Set Up API Key

Create a `.env` file in the project root:

```bash
echo "ANTHROPIC_API_KEY=your_key_here" > .env
```

Replace `your_key_here` with your actual Anthropic API key.

## 3. Start the Server

```bash
python main.py
```

The API will be available at `http://localhost:8000`

You can also use:
```bash
uvicorn main:app --reload
```

## 4. Test the API

### Option A: Using the test script

In a new terminal:
```bash
python test_sample.py
```

### Option B: Using curl

```bash
curl -X POST "http://localhost:8000/evaluate" \
  -H "Content-Type: application/json" \
  -d '{
    "final_answer": "Your tax liability is $5,000 based on your income.",
    "thinking_trace": "Calculated based on income and standard deductions...",
    "tool_calls": [],
    "context": {"user_income": 75000},
    "persona": "tax_manager"
  }'
```

### Option C: Using Python requests

```python
import requests

response = requests.post("http://localhost:8000/evaluate", json={
    "final_answer": "Your answer here",
    "thinking_trace": "Optional reasoning",
    "tool_calls": [],
    "context": {},
    "persona": "financial_planner"
})

print(response.json())
```

## 5. View API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Expected Response Format

```json
{
  "evaluation_id": "uuid",
  "scores": [
    {
      "dimension": "accuracy",
      "score": 8.5,
      "explanation": "...",
      "criteria_satisfied": true,
      "flags": []
    }
  ],
  "overall_score": 8.5,
  "summary": "Evaluation summary..."
}
```

## Troubleshooting

- **"ANTHROPIC_API_KEY not found"**: Make sure your `.env` file exists and contains the API key
- **Connection errors**: Ensure the server is running on port 8000
- **Import errors**: Make sure all dependencies are installed: `pip install -r requirements.txt`

