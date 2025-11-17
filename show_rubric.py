"""
Display the evaluation rubric/criteria
"""
import yaml
from pathlib import Path

def show_rubric(config_path="config/default_eval_suite.yaml"):
    """Display the evaluation rubric"""
    
    config_file = Path(config_path)
    if not config_file.exists():
        print(f"❌ Config file not found: {config_path}")
        return
    
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    print("=" * 80)
    print("EVALUATION RUBRIC / CRITERIA")
    print("=" * 80)
    print(f"\n📋 Evaluation Suite: {config.get('name', 'N/A')}")
    print(f"   Suite ID: {config.get('suite_id', 'N/A')}")
    
    print("\n" + "=" * 80)
    print("MASTER PROMPT")
    print("=" * 80)
    print(config.get('master_prompt', 'N/A'))
    
    print("\n" + "=" * 80)
    print("EVALUATION DIMENSIONS & RUBRICS")
    print("=" * 80)
    
    for sub_prompt in config.get('sub_prompts', []):
        dimension = sub_prompt.get('dimension', 'unknown')
        prompt = sub_prompt.get('prompt', '')
        
        print(f"\n{'─' * 80}")
        print(f"📊 {dimension.upper()}")
        print(f"{'─' * 80}")
        print(f"\n{prompt}")
        
        # Find corresponding criteria
        for criteria in config.get('criteria', []):
            if criteria.get('dimension') == dimension:
                print(f"\n📏 PASS/FAIL CRITERIA:")
                print(f"   Pass Threshold: {criteria.get('pass_threshold', 'N/A')}/10")
                print(f"   Auto-Fail: {'Yes' if criteria.get('auto_fail') else 'No'}")
                if criteria.get('fatal_issues'):
                    print(f"   Fatal Issues: {', '.join(criteria.get('fatal_issues', []))}")
                if criteria.get('banned_patterns'):
                    print(f"   Banned Patterns: {', '.join(criteria.get('banned_patterns', []))}")
                break
        
        # Find corresponding metrics
        for metric in config.get('metrics', []):
            if metric.get('metric_id') == dimension:
                print(f"\n📈 SCORING GUIDELINES:")
                guidelines = metric.get('scoring_guidelines', {})
                for score, desc in sorted(guidelines.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 0, reverse=True):
                    print(f"   {score}/10: {desc}")
                break
    
    print("\n" + "=" * 80)
    print("END OF RUBRIC")
    print("=" * 80)

if __name__ == "__main__":
    import sys
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config/default_eval_suite.yaml"
    show_rubric(config_path)

