"""
Test script for batch evaluation functionality
"""
import requests
import json
import sys

def test_batch_evaluation():
    """Test batch evaluation with sample test cases"""
    
    # Load sample test suite
    try:
        with open('test_suites/sample_test_suite.json', 'r') as f:
            test_suite = json.load(f)
    except FileNotFoundError:
        print("❌ Error: test_suites/sample_test_suite.json not found")
        return
    
    print("=" * 70)
    print("BATCH EVALUATION TEST")
    print("=" * 70)
    print(f"\n📋 Test Cases: {len(test_suite['test_cases'])}")
    
    for i, tc in enumerate(test_suite['test_cases'], 1):
        print(f"   {i}. {tc['test_case_id']}: {tc['prompt'][:50]}...")
    
    print("\n🔄 Sending batch evaluation request...")
    
    try:
        # Prepare request
        request_data = {
            "test_cases": test_suite['test_cases'],
            "generate_outputs": True,
            "include_thinking": True
        }
        
        # Send request
        response = requests.post(
            "http://localhost:8000/batch/evaluate",
            json=request_data,
            timeout=300  # 5 minutes for batch processing
        )
        
        if response.status_code != 200:
            print(f"\n❌ Error {response.status_code}:")
            print(response.text)
            return
        
        result = response.json()
        
        print("✅ Batch evaluation completed!")
        print("\n" + "=" * 70)
        print("BATCH RESULTS SUMMARY")
        print("=" * 70)
        print(f"Batch ID: {result['batch_id']}")
        print(f"Total Cases: {result['summary']['total_cases']}")
        print(f"Completed: {result['summary']['completed_cases']}")
        print(f"Failed: {result['summary']['failed_cases']}")
        print(f"Overall Pass Rate: {result['summary']['overall_pass_rate']:.2%}")
        print(f"Processing Time: {result['summary']['total_processing_time']:.2f}s")
        
        print("\n📊 Average Scores by Dimension:")
        for dim, score in result['summary']['avg_scores'].items():
            print(f"   {dim}: {score:.2f}/10")
        
        print("\n✅ Pass Rates by Dimension:")
        for dim, rate in result['summary']['pass_rates'].items():
            print(f"   {dim}: {rate:.2%}")
        
        print("\n📝 Individual Test Case Results:")
        print("-" * 70)
        for tc_result in result['test_case_results']:
            print(f"\n{tc_result['test_case_id']}:")
            print(f"   Prompt: {tc_result['prompt'][:60]}...")
            if tc_result.get('evaluation'):
                print(f"   Overall Score: {tc_result['evaluation'].get('overall_score', 'N/A')}/10")
                print(f"   Dimensions: ", end="")
                if tc_result['evaluation'].get('scores'):
                    dim_scores = {s['dimension']: s['score'] for s in tc_result['evaluation']['scores']}
                    print(", ".join([f"{k}: {v:.1f}" for k, v in dim_scores.items()]))
            if tc_result.get('comparison_metrics'):
                comp = tc_result['comparison_metrics']
                if comp.get('alignment_score'):
                    print(f"   Alignment Score: {comp['alignment_score']:.2f}/10")
        
        # Save results
        with open('batch_results.json', 'w') as f:
            json.dump(result, f, indent=2, default=str)
        print("\n💾 Full results saved to batch_results.json")
        
        print("\n" + "=" * 70)
        print("✅ TEST COMPLETE!")
        print("=" * 70)
        
        # Test export
        print("\n🔄 Testing export functionality...")
        batch_id = result['batch_id']
        
        for fmt in ['json', 'csv']:
            export_response = requests.get(
                f"http://localhost:8000/batch/export/{batch_id}",
                params={"format": fmt}
            )
            if export_response.status_code == 200:
                filename = f"batch_results.{fmt}"
                with open(filename, 'wb') as f:
                    f.write(export_response.content)
                print(f"   ✅ Exported to {filename}")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Server not running!")
        print("   Start it with: python main.py")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_batch_evaluation()

