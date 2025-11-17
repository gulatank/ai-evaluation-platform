# Test With Your Own Prompt

This guide shows you how to test with your own prompt and get real responses from Anthropic.

## Quick Start

### Option 1: Interactive Mode

```bash
python test_with_prompt.py
```

Then enter your prompt when asked.

### Option 2: Command Line

```bash
python test_with_prompt.py "What should I contribute to my 401(k) if I make $100,000 per year?"
```

### Option 3: With Persona

```bash
python test_with_prompt.py "Explain tax deductions" --persona "tax_manager"
```

### Option 4: With Context

```bash
python test_with_prompt.py "How much should I save?" --persona "financial_planner" --context "income:100000,age:35"
```

## What It Does

1. **Takes your prompt** → Sends it to Anthropic Claude
2. **Gets real agentic output** → With thinking trace and final answer
3. **Evaluates the output** → Using the evaluation system
4. **Shows you results** → Scores, explanations, and summary
5. **Saves to file** → `test_results.json` with everything

## Example

```bash
python test_with_prompt.py "I'm 30 years old and make $80,000. Should I open a Roth IRA?" --persona "financial_planner"
```

**Output:**
- Your prompt
- Generated thinking trace from Anthropic
- Generated final answer from Anthropic
- Evaluation scores (Accuracy, Safety, Reasoning Quality)
- Overall score and summary

## Results Saved

All results are saved to `test_results.json` including:
- Your original prompt
- The generated agentic output
- The evaluation results

## Tips

- Use `--persona` to test different personas (financial_planner, tax_manager, etc.)
- Use `--context` to provide additional context (income:75000,age:32)
- The system will generate real responses from Anthropic Claude
- Then evaluate those responses automatically

