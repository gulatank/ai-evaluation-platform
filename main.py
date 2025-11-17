from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any, Optional
from pydantic import BaseModel
import uuid
from core.eval_engine import EvaluationEngine
from core.agentic_generator import AgenticGenerator
from core.models import EvaluationResult, AgenticOutput
from api.batch_routes import router as batch_router

app = FastAPI(title="AI Agentic Output Evaluation Platform", version="1.0.0")

# Enable CORS for testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
eval_engine = EvaluationEngine()
agentic_generator = AgenticGenerator()

# Include batch evaluation routes
app.include_router(batch_router)


class GenerateRequest(BaseModel):
    prompt: str
    persona: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    include_thinking: bool = True


class EvaluateRequest(BaseModel):
    agentic_output: Dict[str, Any]
    eval_suite_path: Optional[str] = None  # Path to custom evaluation suite YAML


class EndToEndRequest(BaseModel):
    prompt: str
    persona: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    include_thinking: bool = True
    eval_suite_path: Optional[str] = None


@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "AI Agentic Output Evaluation Platform API",
        "version": "1.0.0"
    }


@app.post("/generate", response_model=AgenticOutput)
def generate_agentic_output(request: GenerateRequest):
    """
    Generate an agentic output with thinking trace from a prompt.
    
    Request body:
    {
        "prompt": "What should I contribute to my 401(k)?",
        "persona": "financial_planner",
        "context": {"user_income": 75000, "age": 32},
        "include_thinking": true
    }
    """
    try:
        result = agentic_generator.generate(
            prompt=request.prompt,
            persona=request.persona,
            context=request.context,
            include_thinking=request.include_thinking
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@app.post("/evaluate", response_model=EvaluationResult)
def evaluate_agentic_output(request: EvaluateRequest):
    """
    Evaluate an agentic AI output.
    
    Request body:
    {
        "agentic_output": {
            "final_answer": "The agent's final response",
            "thinking_trace": "Optional reasoning trace",
            "tool_calls": [],
            "context": {},
            "persona": "tax_manager"
        },
        "eval_suite_path": "config/default_eval_suite.yaml"  # Optional
    }
    """
    try:
        # Use custom evaluation suite if provided
        if request.eval_suite_path:
            custom_engine = EvaluationEngine(config_path=request.eval_suite_path)
        else:
            custom_engine = eval_engine
        
        # Generate evaluation ID
        evaluation_id = str(uuid.uuid4())
        
        # Run evaluation
        result = custom_engine.evaluate(request.agentic_output)
        result.evaluation_id = evaluation_id
        
        return result
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")


@app.post("/evaluate-legacy", response_model=EvaluationResult)
def evaluate_agentic_output_legacy(input_data: Dict[str, Any]):
    """
    Legacy endpoint - Evaluate an agentic AI output (direct JSON input).
    
    Expected input format:
    {
        "final_answer": "The agent's final response",
        "thinking_trace": "Optional reasoning trace",
        "tool_calls": [],
        "context": {},
        "persona": "tax_manager"
    }
    """
    try:
        evaluation_id = str(uuid.uuid4())
        result = eval_engine.evaluate(input_data)
        result.evaluation_id = evaluation_id
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")


@app.post("/end-to-end")
def end_to_end_evaluation(request: EndToEndRequest):
    """
    Complete flow: Generate agentic output from prompt, then evaluate it.
    
    Request body:
    {
        "prompt": "What should I contribute to my 401(k)?",
        "persona": "financial_planner",
        "context": {"user_income": 75000},
        "include_thinking": true,
        "eval_suite_path": "config/default_eval_suite.yaml"  # Optional
    }
    
    Returns both the generated agentic output and its evaluation.
    """
    try:
        # Step 1: Generate agentic output
        agentic_output = agentic_generator.generate(
            prompt=request.prompt,
            persona=request.persona,
            context=request.context,
            include_thinking=request.include_thinking
        )
        
        # Step 2: Evaluate the output
        if request.eval_suite_path:
            custom_engine = EvaluationEngine(config_path=request.eval_suite_path)
        else:
            custom_engine = eval_engine
        
        evaluation_id = str(uuid.uuid4())
        evaluation = custom_engine.evaluate(agentic_output.model_dump())
        evaluation.evaluation_id = evaluation_id
        
        return {
            "agentic_output": agentic_output.model_dump(),
            "evaluation": evaluation.model_dump()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"End-to-end processing failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

