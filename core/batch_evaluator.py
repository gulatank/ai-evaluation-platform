import time
import uuid
from typing import List, Dict
from datetime import datetime
from core.agentic_generator import AgenticGenerator
from core.eval_engine import EvaluationEngine
from core.golden_answer_comparator import GoldenAnswerComparator
from models.batch_models import (
    TestCase, BatchEvaluationRequest, BatchEvaluationResult,
    TestCaseResult, BatchSummary, ComparisonMetrics
)


class BatchEvaluator:
    """Orchestrates batch evaluation of multiple test cases"""
    
    def __init__(self, eval_suite_path: str = "config/default_eval_suite.yaml"):
        self.agentic_generator = AgenticGenerator()
        self.eval_engine = EvaluationEngine(config_path=eval_suite_path)
        self.golden_comparator = GoldenAnswerComparator()
        self._results_storage: Dict[str, BatchEvaluationResult] = {}
    
    def evaluate_batch(self, request: BatchEvaluationRequest) -> BatchEvaluationResult:
        """
        Evaluate a batch of test cases.
        
        Args:
            request: BatchEvaluationRequest with test cases
            
        Returns:
            BatchEvaluationResult with all test case results and summary
        """
        batch_id = str(uuid.uuid4())
        start_time = time.time()
        
        test_case_results = []
        completed = 0
        failed = 0
        
        for test_case in request.test_cases:
            try:
                case_start = time.time()
                
                # Step 1: Generate agentic output (if needed)
                if request.generate_outputs:
                    agentic_output = self.agentic_generator.generate(
                        prompt=test_case.prompt,
                        persona=test_case.persona,
                        context=test_case.context,
                        include_thinking=request.include_thinking
                    )
                else:
                    # If not generating, we'd need agentic_output in test_case
                    # For now, we'll generate it
                    agentic_output = self.agentic_generator.generate(
                        prompt=test_case.prompt,
                        persona=test_case.persona,
                        context=test_case.context,
                        include_thinking=request.include_thinking
                    )
                
                # Step 2: Evaluate the generated output
                eval_result = self.eval_engine.evaluate(agentic_output.model_dump())
                
                # Step 3: Compare with golden answer
                comparison = self.golden_comparator.compare(
                    generated_answer=agentic_output.final_answer,
                    golden_answer=test_case.golden_answer,
                    prompt=test_case.prompt
                )
                
                # Step 4: Determine pass/fail status per dimension
                pass_status = self._calculate_pass_status(eval_result)
                
                # Step 5: Create test case result
                case_time = time.time() - case_start
                test_case_result = TestCaseResult(
                    test_case_id=test_case.test_case_id,
                    prompt=test_case.prompt,
                    golden_answer=test_case.golden_answer,
                    generated_output=agentic_output,
                    evaluation=eval_result,
                    comparison_metrics=comparison,
                    pass_status=pass_status,
                    processing_time=case_time
                )
                
                test_case_results.append(test_case_result)
                completed += 1
                
            except Exception as e:
                failed += 1
                # Create a failed test case result
                test_case_result = TestCaseResult(
                    test_case_id=test_case.test_case_id,
                    prompt=test_case.prompt,
                    golden_answer=test_case.golden_answer,
                    comparison_metrics=ComparisonMetrics(
                        comparison_explanation=f"Processing failed: {str(e)}"
                    ),
                    pass_status={},
                    processing_time=None
                )
                test_case_results.append(test_case_result)
        
        # Calculate summary statistics
        total_time = time.time() - start_time
        summary = self._calculate_summary(
            test_case_results, completed, failed, total_time
        )
        
        # Create batch result
        batch_result = BatchEvaluationResult(
            batch_id=batch_id,
            test_case_results=test_case_results,
            summary=summary,
            created_at=datetime.now().isoformat()
        )
        
        # Store result
        self._results_storage[batch_id] = batch_result
        
        return batch_result
    
    def _calculate_pass_status(self, eval_result) -> Dict[str, bool]:
        """Calculate pass/fail status for each dimension"""
        pass_status = {}
        
        for score in eval_result.scores:
            dimension = score.dimension
            # Pass if criteria_satisfied is True
            pass_status[dimension] = score.criteria_satisfied
        
        return pass_status
    
    def _calculate_summary(
        self, 
        results: List[TestCaseResult],
        completed: int,
        failed: int,
        total_time: float
    ) -> BatchSummary:
        """Calculate aggregate summary statistics"""
        total = len(results)
        
        # Calculate average scores per dimension
        dimension_scores = {}
        dimension_counts = {}
        
        for result in results:
            if result.evaluation and result.evaluation.scores:
                for score in result.evaluation.scores:
                    dim = score.dimension
                    if dim not in dimension_scores:
                        dimension_scores[dim] = 0.0
                        dimension_counts[dim] = 0
                    dimension_scores[dim] += score.score
                    dimension_counts[dim] += 1
        
        avg_scores = {
            dim: dimension_scores[dim] / dimension_counts[dim]
            for dim in dimension_scores
            if dimension_counts[dim] > 0
        }
        
        # Calculate pass rates per dimension
        dimension_passes = {}
        dimension_totals = {}
        
        for result in results:
            for dim, passed in result.pass_status.items():
                if dim not in dimension_passes:
                    dimension_passes[dim] = 0
                    dimension_totals[dim] = 0
                dimension_totals[dim] += 1
                if passed:
                    dimension_passes[dim] += 1
        
        pass_rates = {
            dim: dimension_passes[dim] / dimension_totals[dim]
            for dim in dimension_passes
            if dimension_totals[dim] > 0
        }
        
        # Calculate overall pass rate (all dimensions must pass)
        overall_passes = sum(
            1 for result in results
            if result.pass_status and all(result.pass_status.values())
        )
        overall_pass_rate = overall_passes / total if total > 0 else 0.0
        
        return BatchSummary(
            total_cases=total,
            completed_cases=completed,
            failed_cases=failed,
            avg_scores=avg_scores,
            pass_rates=pass_rates,
            overall_pass_rate=overall_pass_rate,
            total_processing_time=total_time
        )
    
    def get_batch_result(self, batch_id: str) -> BatchEvaluationResult:
        """Retrieve a stored batch result"""
        if batch_id not in self._results_storage:
            raise ValueError(f"Batch result not found: {batch_id}")
        return self._results_storage[batch_id]

