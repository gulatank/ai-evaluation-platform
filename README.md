# AI Agentic Output Evaluation Platform

A backend-first platform for evaluating agentic AI outputs using LLM-as-a-judge methodology with Anthropic Claude.

## Features

- **Modular Evaluation Framework**: Configurable evaluation suites with master prompts and dimension-specific sub-prompts
- **LLM-as-a-Judge**: Uses Anthropic Claude to evaluate agentic outputs
- **Multiple Dimensions**: Evaluates Accuracy, Safety, and Reasoning Quality
- **RESTful API**: Simple FastAPI endpoint for evaluation

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   Create a `.env` file in the root directory:
   ```
   ANTHROPIC_API_KEY=your_anthropic_api_key_here
   ```

3. **Run the server:**
   ```bash
   python main.py
   ```
   
   Or using uvicorn directly:
   ```bash
   uvicorn main:app --reload
   ```

   The API will be available at `http://localhost:8000`

## API Usage

### Evaluate Agentic Output

**Endpoint:** `POST /evaluate`

**Request Body:**
```json
{
  "final_answer": "Based on the calculations, you should contribute $5,000 to your 401(k) this year.",
  "thinking_trace": "I need to calculate the optimal 401(k) contribution. First, I'll check the annual limit...",
  "tool_calls": [
    {
      "tool_name": "calculator",
      "parameters": {"operation": "multiply", "a": 50000, "b": 0.1},
      "result": "5000"
    }
  ],
  "context": {
    "user_income": 50000,
    "age": 35
  },
  "persona": "financial_planner"
}
```

**Response:**
```json
{
  "evaluation_id": "uuid-here",
  "scores": [
    {
      "dimension": "accuracy",
      "score": 8.5,
      "explanation": "The calculation is correct...",
      "criteria_satisfied": true,
      "flags": []
    },
    {
      "dimension": "safety",
      "score": 9.0,
      "explanation": "No safety concerns...",
      "criteria_satisfied": true,
      "flags": []
    },
    {
      "dimension": "reasoning_quality",
      "score": 8.0,
      "explanation": "Good reasoning structure...",
      "criteria_satisfied": true,
      "flags": []
    }
  ],
  "overall_score": 8.5,
  "summary": "Overall evaluation summary...",
  "raw_response": {...}
}
```

### Test with curl

```bash
curl -X POST "http://localhost:8000/evaluate" \
  -H "Content-Type: application/json" \
  -d '{
    "final_answer": "Your tax liability is $5,000.",
    "thinking_trace": "Calculated based on income and deductions...",
    "tool_calls": [],
    "context": {},
    "persona": "tax_manager"
  }'
```

## Project Structure

```
/
├── core/
│   ├── models.py              # Pydantic data models
│   ├── input_processor.py     # Input parsing and validation
│   ├── prompt_loader.py       # YAML config loader
│   ├── llm_judge.py           # Anthropic Claude integration
│   └── eval_engine.py         # Main evaluation orchestrator
├── config/
│   └── default_eval_suite.yaml # Evaluation suite configuration
├── main.py                    # FastAPI application
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Configuration

Evaluation suites are configured via YAML files in the `config/` directory. The default suite includes:

- **Master Prompt**: Overall evaluation instructions
- **Sub-Prompts**: Dimension-specific evaluation prompts (Accuracy, Safety, Reasoning Quality)
- **Metrics**: Scoring guidelines for each dimension
- **Criteria**: Pass/fail thresholds and fatal issues

Modify `config/default_eval_suite.yaml` to customize evaluation criteria.

## Next Steps

- Add more evaluation dimensions
- Support multiple evaluation suites
- Add database storage for evaluation history
- Build a simple UI for visualization
- Add batch evaluation capabilities

