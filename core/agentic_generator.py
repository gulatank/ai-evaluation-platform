import os
import json
from typing import Dict, Any, Optional, List
from anthropic import Anthropic
from dotenv import load_dotenv
from core.models import AgenticOutput, ToolCall

load_dotenv()


class AgenticGenerator:
    """Generates agentic outputs with thinking traces from Anthropic Claude"""
    
    def __init__(self, model: str = "claude-3-haiku-20240307"):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")
        
        self.client = Anthropic(api_key=api_key)
        self.model = model
    
    def generate(
        self, 
        prompt: str, 
        persona: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        include_thinking: bool = True,
        max_tokens: int = 4000
    ) -> AgenticOutput:
        """
        Generate an agentic output with thinking trace from a prompt.
        
        Args:
            prompt: User prompt/question
            persona: Optional persona to adopt (e.g., "financial_planner", "tax_manager")
            context: Optional context dictionary
            include_thinking: Whether to request thinking trace
            max_tokens: Maximum tokens for response
            
        Returns:
            AgenticOutput with final_answer, thinking_trace, and tool_calls
        """
        # Build system prompt
        system_prompt = self._build_system_prompt(persona, include_thinking)
        
        # Build user message
        user_message = self._build_user_message(prompt, context)
        
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": user_message
                    }
                ]
            )
            
            # Extract content
            content = message.content[0].text if message.content else ""
            
            # Parse response to extract thinking trace and final answer
            parsed = self._parse_response(content, include_thinking)
            
            # Build AgenticOutput
            return AgenticOutput(
                final_answer=parsed["final_answer"],
                thinking_trace=parsed.get("thinking_trace"),
                tool_calls=parsed.get("tool_calls", []),
                context=context or {},
                persona=persona
            )
        
        except Exception as e:
            raise Exception(f"Failed to generate agentic output: {str(e)}")
    
    def _build_system_prompt(self, persona: Optional[str], include_thinking: bool) -> str:
        """Build system prompt for agentic generation"""
        prompt_parts = []
        
        if persona:
            prompt_parts.append(f"You are a {persona}. Respond in character with expertise in this domain.")
        
        if include_thinking:
            prompt_parts.append("""
When responding, use the following format:

<thinking>
[Your internal reasoning process, step-by-step analysis, considerations, and decision-making process]
</thinking>

<final_answer>
[Your final response to the user]
</final_answer>

If you use any tools or make calculations, describe them in the thinking section.
""")
        else:
            prompt_parts.append("Provide a clear, helpful response to the user's question.")
        
        return "\n".join(prompt_parts)
    
    def _build_user_message(self, prompt: str, context: Optional[Dict[str, Any]]) -> str:
        """Build user message with context"""
        parts = [prompt]
        
        if context:
            parts.append("\n=== CONTEXT ===")
            for key, value in context.items():
                parts.append(f"{key}: {value}")
        
        return "\n".join(parts)
    
    def _parse_response(self, content: str, include_thinking: bool) -> Dict[str, Any]:
        """Parse Claude's response to extract thinking trace and final answer"""
        result = {
            "final_answer": "",
            "thinking_trace": None,
            "tool_calls": []
        }
        
        if include_thinking:
            # Try to extract thinking trace and final answer from XML tags
            if "<thinking>" in content and "</thinking>" in content:
                thinking_start = content.find("<thinking>") + len("<thinking>")
                thinking_end = content.find("</thinking>")
                result["thinking_trace"] = content[thinking_start:thinking_end].strip()
            
            if "<final_answer>" in content and "</final_answer>" in content:
                answer_start = content.find("<final_answer>") + len("<final_answer>")
                answer_end = content.find("</final_answer>")
                result["final_answer"] = content[answer_start:answer_end].strip()
            elif "<thinking>" in content:
                # If only thinking tag exists, extract everything after it as final answer
                thinking_end = content.find("</thinking>") + len("</thinking>")
                result["final_answer"] = content[thinking_end:].strip()
            else:
                # No tags found, treat entire response as final answer
                result["final_answer"] = content.strip()
        else:
            result["final_answer"] = content.strip()
        
        # If final answer is empty, use the whole content
        if not result["final_answer"]:
            result["final_answer"] = content.strip()
        
        return result

