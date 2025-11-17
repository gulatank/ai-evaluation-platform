from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from core.models import AgenticOutput, EvaluationResult


class TestCase(BaseModel):
    """Single test case with prompt and golden answer"""
    test_case_id: str = Field(..., description="Unique identifier for the test case")
    prompt: str = Field(..., description="User question/prompt")
    golden_answer: str = Field(..., description="Expected/ideal answer")
    persona: Optional[str] = Field(None, description="Optional persona for generation")
    context: Optional[Dict[str, Any]] = Field(default={}, description="Optional context")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Additional metadata")


class BatchEvaluationRequest(BaseModel):
    """Request for batch evaluation"""
    test_cases: List[TestCase] = Field(..., description="List of test cases to evaluate")
    eval_suite_path: Optional[str] = Field(None, description="Path to evaluation suite config")
    generate_outputs: bool = Field(True, description="Whether to generate agentic outputs or use provided ones")
    include_thinking: bool = Field(True, description="Whether to include thinking traces in generation")


class ComparisonMetrics(BaseModel):
    """Metrics comparing generated output vs golden answer"""
    semantic_similarity: Optional[float] = Field(None, ge=0, le=10, description="Semantic similarity score 0-10")
    key_points_coverage: Optional[float] = Field(None, ge=0, le=10, description="Coverage of key points 0-10")
    alignment_score: Optional[float] = Field(None, ge=0, le=10, description="Overall alignment score 0-10")
    comparison_explanation: str = Field("", description="Detailed comparison explanation")


class TestCaseResult(BaseModel):
    """Result for a single test case"""
    test_case_id: str
    prompt: str
    golden_answer: str
    generated_output: Optional[AgenticOutput] = None
    evaluation: EvaluationResult
    comparison_metrics: ComparisonMetrics
    pass_status: Dict[str, bool] = Field(default={}, description="Pass/fail status per dimension")
    processing_time: Optional[float] = Field(None, description="Time taken to process this test case")


class BatchSummary(BaseModel):
    """Summary statistics for batch evaluation"""
    total_cases: int
    completed_cases: int
    failed_cases: int
    avg_scores: Dict[str, float] = Field(default={}, description="Average scores per dimension")
    pass_rates: Dict[str, float] = Field(default={}, description="Pass rate per dimension")
    overall_pass_rate: float = Field(0.0, description="Overall pass rate")
    total_processing_time: Optional[float] = None


class BatchEvaluationResult(BaseModel):
    """Complete batch evaluation result"""
    batch_id: str
    test_case_results: List[TestCaseResult]
    summary: BatchSummary
    created_at: Optional[str] = None

