"""
Run batch evaluation with your own test cases
Usage: python run_custom_batch.py [path_to_test_suite.json]
"""
import requests
import json
import sys
from pathlib import Path

def run_batch_evaluation(test_suite_path):
    """Run batch evaluation with a custom test suite file"""
    
    # Load test suite
    try:
        with open(test_suite_path, 'r') as f:
            if test_suite_path.endswith('.yaml') or test_suite_path.endswith('.yml'):
                import yaml
                test_suite = yaml.safe_load(f)
            else:
                test_suite = json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: File not found: {test_suite_path}")
        return
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return
    
    # Extract test cases
    if isinstance(test_suite, list):
        test_cases = test_suite
    elif isinstance(test_suite, dict) and 'test_cases' in test_suite:
        test_cases = test_suite['test_cases']
    else:
        print("❌ Error: Invalid test suite format. Expected list or dict with 'test_cases' key")
        return
    
    print("=" * 70)
    print("BATCH EVALUATION")
    print("=" * 70)
    print(f"\n📋 Test Cases: {len(test_cases)}")
    for i, tc in enumerate(test_cases, 1):
        tc_id = tc.get('test_case_id', f'tc_{i}')
        prompt = tc.get('prompt', '')[:50]
        print(f"   {i}. {tc_id}: {prompt}...")
    
    print("\n🔄 Sending batch evaluation request...")
    print("   (This may take a few minutes depending on number of test cases)")
    
    try:
        response = requests.post(
            "http://localhost:8000/batch/evaluate",
            json={
                "test_cases": test_cases,
                "generate_outputs": True,
                "include_thinking": True
            },
            timeout=600  # 10 minutes
        )
        
        if response.status_code != 200:
            print(f"\n❌ Error {response.status_code}:")
            print(response.text)
            return
        
        result = response.json()
        
        print("✅ Batch evaluation completed!")
        print("\n" + "=" * 70)
        print("RESULTS SUMMARY")
        print("=" * 70)
        print(f"Batch ID: {result['batch_id']}")
        print(f"Total Cases: {result['summary']['total_cases']}")
        print(f"Completed: {result['summary']['completed_cases']}")
        print(f"Failed: {result['summary']['failed_cases']}")
        print(f"Overall Pass Rate: {result['summary']['overall_pass_rate']:.2%}")
        print(f"Processing Time: {result['summary']['total_processing_time']:.2f}s")
        
        print("\n📊 Average Scores:")
        for dim, score in result['summary']['avg_scores'].items():
            print(f"   {dim}: {score:.2f}/10")
        
        print("\n✅ Pass Rates:")
        for dim, rate in result['summary']['pass_rates'].items():
            print(f"   {dim}: {rate:.2%}")
        
        # Save results
        output_file = f"batch_results_{result['batch_id'][:8]}.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\n💾 Full results saved to: {output_file}")
        
        # Export CSV
        csv_file = f"batch_results_{result['batch_id'][:8]}.csv"
        export_response = requests.get(
            f"http://localhost:8000/batch/export/{result['batch_id']}",
            params={"format": "csv"}
        )
        if export_response.status_code == 200:
            with open(csv_file, 'wb') as f:
                f.write(export_response.content)
            print(f"💾 CSV export saved to: {csv_file}")
        
        print("\n" + "=" * 70)
        print("✅ COMPLETE!")
        print("=" * 70)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Server not running!")
        print("   Start it with: python main.py")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_suite_path = sys.argv[1]
    else:
        # Interactive mode
        print("Enter path to your test suite file:")
        print("  (e.g., test_suites/my_tests.json)")
        test_suite_path = input("> ").strip()
        
        if not test_suite_path:
            test_suite_path = "test_suites/sample_test_suite.json"
            print(f"Using default: {test_suite_path}")
    
    run_batch_evaluation(test_suite_path)

