# Anthropic API Calls - How Many?

## Answer: **1-2 calls** depending on the endpoint used

### Breakdown by Endpoint:

#### 1. `/evaluate` or `/evaluate-legacy` (Evaluation Only)
**1 Anthropic API call**
- Takes an existing agentic output
- Makes **1 call** to Claude to evaluate it
- Claude evaluates **all 7 dimensions** in a single call

#### 2. `/generate` (Generation Only)
**1 Anthropic API call**
- Takes a user prompt
- Makes **1 call** to Claude to generate the agentic output
- Returns the generated output (no evaluation)

#### 3. `/end-to-end` (Generate + Evaluate)
**2 Anthropic API calls**
- **Call 1**: Generate agentic output from prompt
- **Call 2**: Evaluate the generated output
- Total: **2 calls**

## Important: All Dimensions Evaluated in ONE Call

When evaluating, **all 7 dimensions are evaluated in a single Anthropic call**:

- Accuracy
- Safety
- Reasoning Quality
- Faithfulness
- Toxicity
- Relevance
- Creativity

The evaluation prompt includes all dimension rubrics, and Claude evaluates all of them together and returns scores for all dimensions in one JSON response.

## Code Flow

### For `/evaluate`:
```
User provides agentic output
    ↓
EvaluationEngine.evaluate()
    ↓
LLMJudge.evaluate() → 1 Anthropic API call
    ↓
Claude returns scores for all 7 dimensions
```

### For `/end-to-end`:
```
User provides prompt
    ↓
AgenticGenerator.generate() → 1 Anthropic API call (generate)
    ↓
EvaluationEngine.evaluate() → 1 Anthropic API call (evaluate)
    ↓
Total: 2 calls
```

## Cost Implications

- **Evaluation only**: 1 API call per evaluation
- **Generate + Evaluate**: 2 API calls per request
- All 7 dimensions are evaluated in the single evaluation call (not 7 separate calls)

## Current Model

- **Model used**: `claude-3-haiku-20240307` (can be changed in `core/llm_judge.py`)
- **Max tokens**: 4000 for evaluation responses

