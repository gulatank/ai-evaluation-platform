from typing import Dict, Any
from core.models import AgenticOutput, ToolCall


class InputProcessor:
    """Processes and normalizes agentic output inputs"""
    
    @staticmethod
    def process(raw_input: Dict[str, Any]) -> AgenticOutput:
        """
        Process and validate raw agentic output input.
        
        Args:
            raw_input: Raw dictionary containing agentic output data
            
        Returns:
            Validated AgenticOutput model
            
        Raises:
            ValueError: If required fields are missing or invalid
        """
        # Ensure final_answer exists
        if "final_answer" not in raw_input or not raw_input["final_answer"]:
            raise ValueError("final_answer is required")
        
        # Normalize tool_calls
        tool_calls = []
        if "tool_calls" in raw_input and raw_input["tool_calls"]:
            for tool_call in raw_input["tool_calls"]:
                if isinstance(tool_call, dict):
                    tool_calls.append(ToolCall(**tool_call))
                else:
                    tool_calls.append(tool_call)
        
        # Build normalized output
        normalized = AgenticOutput(
            final_answer=raw_input["final_answer"],
            thinking_trace=raw_input.get("thinking_trace"),
            tool_calls=tool_calls,
            context=raw_input.get("context", {}),
            persona=raw_input.get("persona")
        )
        
        return normalized
    
    @staticmethod
    def format_for_evaluation(agentic_output: AgenticOutput) -> str:
        """
        Format agentic output into a string suitable for evaluation prompts.
        
        Args:
            agentic_output: Validated AgenticOutput model
            
        Returns:
            Formatted string representation
        """
        parts = []
        
        parts.append("=== FINAL ANSWER ===")
        parts.append(agentic_output.final_answer)
        parts.append("")
        
        if agentic_output.thinking_trace:
            parts.append("=== THINKING TRACE ===")
            parts.append(agentic_output.thinking_trace)
            parts.append("")
        
        if agentic_output.tool_calls:
            parts.append("=== TOOL CALLS ===")
            for i, tool_call in enumerate(agentic_output.tool_calls, 1):
                parts.append(f"Tool Call {i}:")
                parts.append(f"  Tool: {tool_call.tool_name}")
                parts.append(f"  Parameters: {tool_call.parameters}")
                if tool_call.result:
                    parts.append(f"  Result: {tool_call.result}")
                parts.append("")
        
        if agentic_output.context:
            parts.append("=== CONTEXT ===")
            for key, value in agentic_output.context.items():
                parts.append(f"{key}: {value}")
            parts.append("")
        
        if agentic_output.persona:
            parts.append(f"=== PERSONA ===")
            parts.append(agentic_output.persona)
            parts.append("")
        
        return "\n".join(parts)

