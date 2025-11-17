from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ToolCall(BaseModel):
    """Represents a tool call made by the agent"""
    tool_name: str
    parameters: Dict[str, Any]
    result: Optional[str] = None


class AgenticOutput(BaseModel):
    """Input model for agentic AI output"""
    final_answer: str = Field(..., description="The final response from the agent")
    thinking_trace: Optional[str] = Field(None, description="Hidden chain of thought or structured reasoning")
    tool_calls: Optional[List[ToolCall]] = Field(default=[], description="List of tool calls made")
    context: Optional[Dict[str, Any]] = Field(default={}, description="Additional context and metadata")
    persona: Optional[str] = Field(None, description="Persona type (e.g., tax_manager, accountant, financial_planner)")


class DimensionScore(BaseModel):
    """Score for a single evaluation dimension"""
    dimension: str
    score: float = Field(..., ge=0, le=10, description="Score from 0-10")
    explanation: str
    criteria_satisfied: bool
    flags: List[str] = Field(default=[], description="Flags like hallucination, risk, etc.")


class EvaluationResult(BaseModel):
    """Output model for evaluation results"""
    evaluation_id: Optional[str] = None
    scores: List[DimensionScore]
    overall_score: Optional[float] = None
    summary: str
    raw_response: Optional[Dict[str, Any]] = None

