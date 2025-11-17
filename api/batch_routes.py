from fastapi import APIRouter, HTTPException, UploadFile, File, Query
from fastapi.responses import FileResponse
from typing import List, Optional
import json
import tempfile
from pathlib import Path
from core.batch_evaluator import BatchEvaluator
from utils.test_suite_loader import TestSuiteLoader
from utils.export_utils import BatchResultsExporter
from models.batch_models import (
    BatchEvaluationRequest, BatchEvaluationResult, TestCase
)

router = APIRouter(prefix="/batch", tags=["batch"])

# Initialize batch evaluator
batch_evaluator = BatchEvaluator()


@router.post("/evaluate", response_model=BatchEvaluationResult)
async def evaluate_batch(request: BatchEvaluationRequest):
    """
    Evaluate a batch of test cases with prompts and golden answers.
    
    Request body:
    {
      "test_cases": [
        {
          "test_case_id": "tc_001",
          "prompt": "What is a Roth IRA?",
          "golden_answer": "A Roth IRA is a retirement account...",
          "persona": "financial_planner",
          "context": {}
        }
      ],
      "eval_suite_path": "config/default_eval_suite.yaml",
      "generate_outputs": true,
      "include_thinking": true
    }
    """
    try:
        result = batch_evaluator.evaluate_batch(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch evaluation failed: {str(e)}")


@router.get("/results/{batch_id}", response_model=BatchEvaluationResult)
async def get_batch_results(batch_id: str):
    """
    Retrieve results for a completed batch evaluation.
    
    Args:
        batch_id: The batch ID returned from /evaluate-batch
    """
    try:
        result = batch_evaluator.get_batch_result(batch_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve results: {str(e)}")


@router.post("/upload-test-suite")
async def upload_test_suite(file: UploadFile = File(...)):
    """
    Upload a test suite file (JSON or YAML) and return parsed test cases.
    
    Expected file format:
    {
      "test_cases": [
        {
          "test_case_id": "tc_001",
          "prompt": "...",
          "golden_answer": "...",
          "persona": "...",
          "context": {}
        }
      ]
    }
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine file type
        file_ext = file.filename.split('.')[-1].lower()
        
        # Parse based on extension
        if file_ext in ['yaml', 'yml']:
            import yaml
            data = yaml.safe_load(content)
        else:
            data = json.loads(content.decode('utf-8'))
        
        # Load test cases
        loader = TestSuiteLoader()
        test_cases = loader.load_from_dict(data)
        
        return {
            "message": f"Successfully loaded {len(test_cases)} test cases",
            "test_cases": [tc.model_dump() for tc in test_cases]
        }
    
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse test suite: {str(e)}")


@router.get("/export/{batch_id}")
async def export_batch_results(
    batch_id: str,
    format: str = Query("json", regex="^(json|csv|summary)$")
):
    """
    Export batch evaluation results to JSON or CSV format.
    
    Args:
        batch_id: The batch ID
        format: Export format - 'json', 'csv', or 'summary' (CSV summary)
    """
    try:
        result = batch_evaluator.get_batch_result(batch_id)
        exporter = BatchResultsExporter()
        
        # Create temporary file
        suffix = '.csv' if format in ['csv', 'summary'] else '.json'
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
        
        # Export based on format
        if format == 'json':
            exporter.export_to_json(result, tmp_path)
            media_type = 'application/json'
        elif format == 'csv':
            exporter.export_to_csv(result, tmp_path)
            media_type = 'text/csv'
        elif format == 'summary':
            exporter.export_summary_csv(result, tmp_path)
            media_type = 'text/csv'
        
        return FileResponse(
            tmp_path,
            media_type=media_type,
            filename=f"batch_{batch_id}_{format}{suffix}"
        )
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

