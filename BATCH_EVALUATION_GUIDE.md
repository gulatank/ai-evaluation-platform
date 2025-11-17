# Batch Evaluation Guide

## Overview

The batch evaluation feature allows you to submit multiple test cases (prompts with golden/expected answers) and evaluate them all at once. The system will:

1. Generate agentic outputs for each prompt
2. Evaluate each output across all 7 dimensions
3. Compare generated outputs against golden answers
4. Record detailed results with reasoning
5. Provide summary statistics

## API Endpoints

### 1. POST /batch/evaluate

Evaluate a batch of test cases.

**Request:**
```json
{
  "test_cases": [
    {
      "test_case_id": "tc_001",
      "prompt": "What is a Roth IRA?",
      "golden_answer": "A Roth IRA is a retirement account...",
      "persona": "financial_planner",
      "context": {},
      "metadata": {}
    }
  ],
  "eval_suite_path": "config/default_eval_suite.yaml",
  "generate_outputs": true,
  "include_thinking": true
}
```

**Response:**
```json
{
  "batch_id": "uuid",
  "test_case_results": [...],
  "summary": {
    "total_cases": 10,
    "completed_cases": 10,
    "failed_cases": 0,
    "avg_scores": {"accuracy": 8.5, ...},
    "pass_rates": {"accuracy": 0.9, ...},
    "overall_pass_rate": 0.85
  }
}
```

### 2. GET /batch/results/{batch_id}

Retrieve results for a completed batch evaluation.

### 3. POST /batch/upload-test-suite

Upload a test suite file (JSON or YAML) and get parsed test cases.

### 4. GET /batch/export/{batch_id}?format=json|csv|summary

Export batch results in various formats.

## Test Suite Format

Create a JSON or YAML file with this structure:

```json
{
  "test_cases": [
    {
      "test_case_id": "tc_001",
      "prompt": "Your question here",
      "golden_answer": "Expected answer here",
      "persona": "financial_planner",
      "context": {"key": "value"},
      "metadata": {"category": "retirement", "difficulty": "basic"}
    }
  ]
}
```

## Usage Examples

### Using Python

```python
import requests

# Load test suite
with open('test_suites/sample_test_suite.json', 'r') as f:
    test_suite = json.load(f)

# Evaluate batch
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
print(f"Pass Rate: {result['summary']['overall_pass_rate']:.2%}")
```

### Using the Test Script

```bash
python test_batch.py
```

### Using curl

```bash
curl -X POST "http://localhost:8000/batch/evaluate" \
  -H "Content-Type: application/json" \
  -d @test_suites/sample_test_suite.json
```

## Results Structure

Each test case result includes:

- **test_case_id**: Unique identifier
- **prompt**: Original prompt
- **golden_answer**: Expected answer
- **generated_output**: Full agentic output (with thinking trace)
- **evaluation**: Complete evaluation with all 7 dimension scores
- **comparison_metrics**: 
  - Semantic similarity (0-10)
  - Key points coverage (0-10)
  - Alignment score (0-10)
  - Comparison explanation
- **pass_status**: Pass/fail for each dimension
- **processing_time**: Time taken for this test case

## Export Options

### JSON Export
```bash
curl "http://localhost:8000/batch/export/{batch_id}?format=json" -o results.json
```

### CSV Export (Detailed)
```bash
curl "http://localhost:8000/batch/export/{batch_id}?format=csv" -o results.csv
```

### CSV Summary
```bash
curl "http://localhost:8000/batch/export/{batch_id}?format=summary" -o summary.csv
```

## Example Test Suite

See `test_suites/sample_test_suite.json` for a complete example with 3 test cases covering:
- Basic retirement account questions
- Financial planning scenarios
- Tax-related queries

## Tips

1. **Start small**: Test with 2-3 cases first
2. **Golden answers**: Make them comprehensive and accurate
3. **Personas**: Use appropriate personas for better evaluation
4. **Context**: Include relevant context for better results
5. **Processing time**: Batch evaluation takes time (1-2 minutes per test case)

## Cost Considerations

Each test case requires:
- 1 API call to generate agentic output
- 1 API call to evaluate (all 7 dimensions)
- 1 API call to compare with golden answer

Total: **3 Anthropic API calls per test case**

