import os
import json
from typing import Dict, Any, Optional
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


class LLMJudge:
    """LLM-as-a-judge executor using Anthropic Claude"""
    
    def __init__(self, model: str = "claude-3-haiku-20240307"):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")
        
        self.client = Anthropic(api_key=api_key)
        self.model = model
    
    def evaluate(self, prompt: str, max_tokens: int = 4000) -> Dict[str, Any]:
        """
        Execute LLM-as-a-judge evaluation.
        
        Args:
            prompt: The complete evaluation prompt
            max_tokens: Maximum tokens for response
            
        Returns:
            Parsed JSON response from the judge
        """
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            # Extract text content
            content = message.content[0].text if message.content else ""
            
            # Try to parse as JSON
            try:
                # Look for JSON in the response (might be wrapped in markdown code blocks)
                content_clean = content.strip()
                if content_clean.startswith("```"):
                    # Extract JSON from code block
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
                return result
            except json.JSONDecodeError:
                # If JSON parsing fails, return raw response with error flag
                return {
                    "error": "Failed to parse JSON response",
                    "raw_response": content,
                    "scores": [],
                    "summary": "Evaluation completed but response was not in expected JSON format"
                }
        
        except Exception as e:
            return {
                "error": str(e),
                "scores": [],
                "summary": f"Evaluation failed: {str(e)}"
            }

