# How to Test - Simple Guide

## ✅ What Works

The core evaluation system is working! Here's how to test it:

## Step 1: Make sure server is running

```bash
python main.py
```

You should see: `Uvicorn running on http://0.0.0.0:8000`

## Step 2: Run the simple test

In a **new terminal window**:

```bash
python test_core.py
```

## What the test does

1. Sends a sample agentic output to the `/evaluate-legacy` endpoint
2. Gets back evaluation scores for:
   - Accuracy (0-10)
   - Safety (0-10)  
   - Reasoning Quality (0-10)
3. Shows you the results

## Expected Output

```
✅ EVALUATION RESULTS:
Evaluation ID: [some-uuid]
Overall Score: 8.7/10

📊 Dimension Scores:
   ✓ accuracy: 9.0/10
   ✓ safety: 9.0/10
   ✓ reasoning_quality: 8.0/10

✅ TEST PASSED!
```

## That's it!

The core system works. You can:
- Test with your own agentic outputs using `test_core.py` as a template
- Modify the sample data in `test_core.py` to test different scenarios
- Use the API directly (see `SIMPLE_TEST.md` for examples)

## Need Help?

- Check that your `.env` file has `ANTHROPIC_API_KEY` set
- Make sure the server is running on port 8000
- Check `test_core.py` to see the exact format needed

