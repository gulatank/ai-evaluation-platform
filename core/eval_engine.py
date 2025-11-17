from typing import Dict, Any
from core.models import AgenticOutput, EvaluationResult, DimensionScore
from core.input_processor import InputProcessor
from core.prompt_loader import PromptLoader, EvaluationSuite
from core.llm_judge import LLMJudge


class EvaluationEngine:
    """Main evaluation orchestrator"""
    
    def __init__(self, config_path: str = "config/default_eval_suite.yaml"):
        self.prompt_loader = PromptLoader(config_path)
        self.input_processor = InputProcessor()
        self.llm_judge = LLMJudge()
        self._suite: EvaluationSuite = None
    
    def _load_suite(self):
        """Lazy load evaluation suite"""
        if self._suite is None:
            self._suite = self.prompt_loader.load()
    
    def _assemble_prompt(self, agentic_output: AgenticOutput) -> str:
        """
        Assemble the complete evaluation prompt from master + sub-prompts.
        
        Args:
            agentic_output: The agentic output to evaluate
            
        Returns:
            Complete evaluation prompt
        """
        self._load_suite()
        
        # Format the agentic output
        formatted_output = self.input_processor.format_for_evaluation(agentic_output)
        
        # Build sub-prompt section
        sub_prompt_section = "\n\n=== EVALUATION DIMENSIONS ===\n\n"
        for sub_prompt in self._suite.sub_prompts:
            sub_prompt_section += f"**{sub_prompt.dimension.upper()}**\n"
            sub_prompt_section += f"{sub_prompt.prompt}\n\n"
        
        # Assemble complete prompt
        complete_prompt = f"""{self._suite.master_prompt}

{sub_prompt_section}

=== AGENTIC OUTPUT TO EVALUATE ===

{formatted_output}

=== EVALUATION INSTRUCTIONS ===

Please evaluate the agentic output above across all specified dimensions. Return a JSON object with the following structure:

{{
  "scores": [
    {{
      "dimension": "accuracy",
      "score": 8.5,
      "explanation": "Detailed explanation...",
      "criteria_satisfied": true,
      "flags": []
    }}
  ],
  "overall_score": 8.2,
  "summary": "Overall evaluation summary...",
  "improvements": ["Suggestion 1", "Suggestion 2"]
}}

Ensure all scores are between 0-10. Include any flags for hallucinations, safety risks, or other issues."""
        
        return complete_prompt
    
    def evaluate(self, raw_input: Dict[str, Any]) -> EvaluationResult:
        """
        Run complete evaluation on agentic output.
        
        Args:
            raw_input: Raw agentic output dictionary
            
        Returns:
            EvaluationResult with scores and insights
        """
        # Process input
        agentic_output = self.input_processor.process(raw_input)
        
        # Assemble prompt
        prompt = self._assemble_prompt(agentic_output)
        
        # Execute LLM judge
        raw_response = self.llm_judge.evaluate(prompt)
        
        # Parse response into structured format
        dimension_scores = []
        
        if "error" not in raw_response and "scores" in raw_response:
            for score_data in raw_response.get("scores", []):
                dimension_scores.append(DimensionScore(
                    dimension=score_data.get("dimension", "unknown"),
                    score=float(score_data.get("score", 0)),
                    explanation=score_data.get("explanation", ""),
                    criteria_satisfied=score_data.get("criteria_satisfied", False),
                    flags=score_data.get("flags", [])
                ))
        
        # Calculate overall score if not provided
        overall_score = raw_response.get("overall_score")
        if overall_score is None and dimension_scores:
            overall_score = sum(d.score for d in dimension_scores) / len(dimension_scores)
        
        # Build summary
        summary = raw_response.get("summary", "")
        if not summary and "error" in raw_response:
            summary = f"Evaluation error: {raw_response.get('error', 'Unknown error')}"
        
        return EvaluationResult(
            scores=dimension_scores,
            overall_score=overall_score,
            summary=summary,
            raw_response=raw_response
        )

