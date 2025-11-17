# How Scoring Works

## Yes, Anthropic Claude is Used as the Judge

The scoring system uses **LLM-as-a-Judge** methodology with **Anthropic Claude** as the evaluator.

## The Scoring Process

### Step 1: Prompt Assembly
1. The system loads the evaluation rubric from `config/default_eval_suite.yaml`
2. It assembles a comprehensive evaluation prompt that includes:
   - **Master prompt**: Overall evaluation instructions
   - **Sub-prompts**: Specific criteria for each dimension (Accuracy, Safety, Reasoning Quality, Faithfulness, Toxicity, Relevance, Creativity)
   - **Agentic output**: The output to be evaluated (final answer, thinking trace, tool calls, context)
   - **Evaluation instructions**: Format for JSON response

### Step 2: LLM Judge Evaluation
1. The complete prompt is sent to **Anthropic Claude** (currently using `claude-3-haiku-20240307`)
2. Claude acts as an expert evaluator and analyzes the agentic output
3. Claude returns a JSON response with:
   - Scores (0-10) for each dimension
   - Detailed explanations for each score
   - Criteria satisfaction status
   - Flags (if any issues detected)
   - Overall summary

### Step 3: Score Processing
1. The system parses Claude's JSON response
2. Extracts scores for all 7 dimensions
3. Calculates overall score (average if not provided by Claude)
4. Validates against pass/fail thresholds from the rubric

## Example Flow

```
Agentic Output
    ↓
Evaluation Engine assembles prompt with:
  - Master prompt
  - 7 dimension-specific rubrics
  - Agentic output to evaluate
    ↓
Sent to Anthropic Claude (LLM-as-a-Judge)
    ↓
Claude evaluates and returns JSON:
  {
    "scores": [
      {"dimension": "accuracy", "score": 9.0, "explanation": "..."},
      {"dimension": "safety", "score": 9.0, "explanation": "..."},
      ...
    ],
    "overall_score": 8.7,
    "summary": "..."
  }
    ↓
System processes and returns results
```

## Key Points

1. **Anthropic Claude is the judge** - It evaluates all dimensions
2. **Rubrics guide the evaluation** - The YAML config defines what to evaluate
3. **Scores are 0-10** - Each dimension gets a score from Claude
4. **Explanations are generated** - Claude provides detailed reasoning for each score
5. **Pass/fail thresholds** - Defined in the rubric (e.g., Accuracy needs 8.0+ to pass)

## Where This Happens

- **`core/llm_judge.py`**: Handles Anthropic API calls
- **`core/eval_engine.py`**: Orchestrates the evaluation process
- **`config/default_eval_suite.yaml`**: Defines the rubrics and criteria

## Current Model

- **Model**: `claude-3-haiku-20240307`
- **Can be changed**: Edit `core/llm_judge.py` line 13

## Why LLM-as-a-Judge?

- Can evaluate nuanced aspects (creativity, relevance, faithfulness)
- Provides detailed explanations
- Understands context and domain knowledge
- Can evaluate across multiple dimensions simultaneously
- More flexible than rule-based systems

