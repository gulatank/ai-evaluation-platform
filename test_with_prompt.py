"""
Test with your own prompt - generates real response from Anthropic and evaluates it
"""
import requests
import json
import sys
import yaml
from pathlib import Path

def _show_rubric_summary():
    """Show a summary of the evaluation rubric"""
    try:
        config_path = Path("config/default_eval_suite.yaml")
        if config_path.exists():
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            
            print("\n📊 EVALUATION DIMENSIONS:")
            for sub_prompt in config.get('sub_prompts', []):
                dimension = sub_prompt.get('dimension', 'unknown')
                prompt = sub_prompt.get('prompt', '')
                # Extract scoring info
                if "Score 0-10" in prompt:
                    score_section = prompt.split("Score 0-10")[1] if "Score 0-10" in prompt else ""
                    print(f"\n   {dimension.upper()}:")
                    for line in score_section.split('\n'):
                        if line.strip() and ('10:' in line or '7-9:' in line or '4-6:' in line or '0-3:' in line):
                            print(f"      {line.strip()}")
                
                # Show pass threshold
                for criteria in config.get('criteria', []):
                    if criteria.get('dimension') == dimension:
                        print(f"      Pass Threshold: {criteria.get('pass_threshold', 'N/A')}/10")
                        break
        else:
            print("   (Rubric config not found)")
    except Exception as e:
        print(f"   (Could not load rubric: {e})")

def test_with_prompt(prompt, persona=None, context=None):
    """Test the complete flow: Prompt → Generate → Evaluate"""
    
    print("=" * 70)
    print("TESTING WITH YOUR PROMPT")
    print("=" * 70)
    print(f"\n📝 YOUR PROMPT:")
    print(f"   {prompt}")
    if persona:
        print(f"\n👤 PERSONA: {persona}")
    if context:
        print(f"📊 CONTEXT: {context}")
    
    print("\n🔄 Step 1: Generating agentic output from Anthropic...")
    
    try:
        # Step 1: Generate agentic output
        generate_response = requests.post(
            "http://localhost:8000/generate",
            json={
                "prompt": prompt,
                "persona": persona,
                "context": context,
                "include_thinking": True
            },
            timeout=120
        )
        
        if generate_response.status_code != 200:
            print(f"❌ Generation failed: {generate_response.status_code}")
            print(generate_response.text)
            return
        
        agentic_output = generate_response.json()
        
        print("✅ Generated!")
        print(f"\n💭 THINKING TRACE:")
        print(f"   {agentic_output.get('thinking_trace', 'N/A')[:300]}...")
        print(f"\n✅ FINAL ANSWER:")
        print(f"   {agentic_output.get('final_answer', 'N/A')}")
        
        print("\n🔄 Step 2: Evaluating the generated output...")
        
        # Step 2: Evaluate the output
        eval_response = requests.post(
            "http://localhost:8000/evaluate-legacy",
            json=agentic_output,
            timeout=60
        )
        
        if eval_response.status_code != 200:
            print(f"❌ Evaluation failed: {eval_response.status_code}")
            print(eval_response.text)
            return
        
        eval_result = eval_response.json()
        
        print("✅ Evaluated!")
        
        # Show rubric first
        print("\n" + "=" * 70)
        print("📋 EVALUATION RUBRIC (for reference)")
        print("=" * 70)
        _show_rubric_summary()
        
        print("\n" + "=" * 70)
        print("📊 EVALUATION RESULTS")
        print("=" * 70)
        print(f"Evaluation ID: {eval_result.get('evaluation_id', 'N/A')}")
        print(f"Overall Score: {eval_result.get('overall_score', 'N/A')}/10")
        print(f"\nSummary: {eval_result.get('summary', 'N/A')}")
        
        print("\n📊 Dimension Scores (Full Details):")
        print("-" * 70)
        for score in eval_result.get('scores', []):
            status = "✓" if score.get('criteria_satisfied') else "✗"
            print(f"\n{'=' * 70}")
            print(f"{status} {score['dimension'].upper()}: {score['score']}/10")
            print(f"{'=' * 70}")
            print(f"\n📝 FULL EXPLANATION:")
            print(f"   {score.get('explanation', 'N/A')}")
            print(f"\n✅ Criteria Satisfied: {'Yes' if score.get('criteria_satisfied') else 'No'}")
            if score.get('flags'):
                print(f"\n⚠️  Flags: {', '.join(score['flags'])}")
            else:
                print(f"\n⚠️  Flags: None")
        
        print("\n" + "=" * 70)
        print("✅ TEST COMPLETE!")
        print("=" * 70)
        
        # Save results
        results = {
            "prompt": prompt,
            "persona": persona,
            "context": context,
            "agentic_output": agentic_output,
            "evaluation": eval_result
        }
        
        with open('test_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        print("\n💾 Results saved to test_results.json")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Server not running!")
        print("   Start it with: python main.py")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Get prompt from command line or use default
    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
    else:
        # Interactive mode
        print("Enter your prompt (or press Enter for default):")
        prompt = input("> ").strip()
        if not prompt:
            prompt = "I make $75,000 per year. How much should I contribute to my 401(k)?"
    
    # Optional: specify persona
    persona = None
    if "--persona" in sys.argv:
        idx = sys.argv.index("--persona")
        if idx + 1 < len(sys.argv):
            persona = sys.argv[idx + 1]
    
    # Optional: specify context (simple format: key:value)
    context = None
    if "--context" in sys.argv:
        idx = sys.argv.index("--context")
        if idx + 1 < len(sys.argv):
            # Parse simple context like "income:75000,age:32"
            context_str = sys.argv[idx + 1]
            context = {}
            for pair in context_str.split(','):
                if ':' in pair:
                    k, v = pair.split(':', 1)
                    # Try to convert to number if possible
                    try:
                        v = int(v) if v.isdigit() else float(v) if '.' in v else v
                    except:
                        pass
                    context[k.strip()] = v
    
    test_with_prompt(prompt, persona, context)

