import json
import yaml
from pathlib import Path
from typing import List
from models.batch_models import TestCase


class TestSuiteLoader:
    """Load test suites from JSON or YAML files"""
    
    @staticmethod
    def load_from_file(file_path: str) -> List[TestCase]:
        """
        Load test cases from a JSON or YAML file.
        
        Expected format:
        {
          "test_cases": [
            {
              "test_case_id": "tc_001",
              "prompt": "What is a Roth IRA?",
              "golden_answer": "A Roth IRA is...",
              "persona": "financial_planner",
              "context": {},
              "metadata": {}
            }
          ]
        }
        
        Args:
            file_path: Path to JSON or YAML file
            
        Returns:
            List of TestCase objects
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Test suite file not found: {file_path}")
        
        with open(path, 'r') as f:
            if path.suffix.lower() in ['.yaml', '.yml']:
                data = yaml.safe_load(f)
            else:
                data = json.load(f)
        
        # Handle different file structures
        if isinstance(data, list):
            # Direct list of test cases
            test_cases_data = data
        elif isinstance(data, dict):
            # Dictionary with 'test_cases' key
            test_cases_data = data.get('test_cases', [])
        else:
            raise ValueError(f"Invalid test suite format in {file_path}")
        
        # Convert to TestCase objects
        test_cases = []
        for i, tc_data in enumerate(test_cases_data):
            # Ensure test_case_id exists
            if 'test_case_id' not in tc_data:
                tc_data['test_case_id'] = f"tc_{i+1:03d}"
            
            test_cases.append(TestCase(**tc_data))
        
        return test_cases
    
    @staticmethod
    def load_from_dict(data: dict) -> List[TestCase]:
        """
        Load test cases from a dictionary.
        
        Args:
            data: Dictionary containing test cases
            
        Returns:
            List of TestCase objects
        """
        if isinstance(data, list):
            test_cases_data = data
        elif isinstance(data, dict) and 'test_cases' in data:
            test_cases_data = data['test_cases']
        else:
            raise ValueError("Invalid data format")
        
        test_cases = []
        for i, tc_data in enumerate(test_cases_data):
            if 'test_case_id' not in tc_data:
                tc_data['test_case_id'] = f"tc_{i+1:03d}"
            test_cases.append(TestCase(**tc_data))
        
        return test_cases

