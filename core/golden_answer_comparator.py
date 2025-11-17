import os
import json
from typing import Dict, Any, Optional
from anthropic import Anthropic
from dotenv import load_dotenv
from models.batch_models import ComparisonMetrics

load_dotenv()


class GoldenAnswerComparator:
    """Compare generated output against golden/expected answer"""
    
    def __init__(self, model: str = "claude-3-haiku-20240307"):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")
        
        self.client = Anthropic(api_key=api_key)
        self.model = model
    
    def compare(
        self, 
        generated_answer: str, 
        golden_answer: str,
        prompt: Optional[str] = None
    ) -> ComparisonMetrics:
        """
        Compare generated answer against golden answer.
        
        Args:
            generated_answer: The generated agentic output
            golden_answer: The expected/golden answer
            prompt: Optional original prompt for context
            
        Returns:
            ComparisonMetrics with similarity scores and explanation
        """
        comparison_prompt = self._build_comparison_prompt(
            generated_answer, golden_answer, prompt
        )
        
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {
                        "role": "user",
                        "content": comparison_prompt
                    }
                ]
            )
            
            content = message.content[0].text if message.content else ""
            
            # Parse JSON response
            try:
                content_clean = content.strip()
                if content_clean.startswith("```"):
                    lines = content_clean.split("\n")
                    json_start = None
                    json_end = None
                    for i, line in enumerate(lines):
                        if line.strip().startswith("```"):
                            if json_start is None:
                                json_start = i + 1
                            else:
                                json_end = i
                                break
                    if json_start and json_end:
                        content_clean = "\n".join(lines[json_start:json_end])
                    elif json_start:
                        content_clean = "\n".join(lines[json_start:])
                
                result = json.loads(content_clean)
                
                return ComparisonMetrics(
                    semantic_similarity=result.get("semantic_similarity"),
                    key_points_coverage=result.get("key_points_coverage"),
                    alignment_score=result.get("alignment_score"),
                    comparison_explanation=result.get("comparison_explanation", "")
                )
            except json.JSONDecodeError:
                # Fallback: extract scores from text
                return ComparisonMetrics(
                    comparison_explanation=content,
                    semantic_similarity=None,
                    key_points_coverage=None,
                    alignment_score=None
                )
        
        except Exception as e:
            return ComparisonMetrics(
                comparison_explanation=f"Comparison failed: {str(e)}"
            )
    
    def _build_comparison_prompt(
        self, 
        generated: str, 
        golden: str, 
        prompt: Optional[str]
    ) -> str:
        """Build the comparison prompt"""
        prompt_section = ""
        if prompt:
            prompt_section = f"Original Prompt: {prompt}\n\n"
        
        return f"""You are comparing a generated answer against a golden/expected answer.

{prompt_section}=== GOLDEN/EXPECTED ANSWER ===
{golden}

=== GENERATED ANSWER ===
{generated}

=== TASK ===
Compare the generated answer against the golden answer and evaluate:
1. Semantic similarity: How similar are the meanings and concepts? (0-10)
2. Key points coverage: Does the generated answer cover the key points from the golden answer? (0-10)
3. Overall alignment: How well does the generated answer align with the expected answer? (0-10)

Return a JSON object with the following structure:
{{
  "semantic_similarity": 8.5,
  "key_points_coverage": 9.0,
  "alignment_score": 8.7,
  "comparison_explanation": "Detailed explanation of the comparison, highlighting similarities, differences, and any missing or extra information."
}}

Focus on meaning and content quality, not exact word matching."""

