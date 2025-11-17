import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel


class SubPrompt(BaseModel):
    """Sub-prompt module for a specific evaluation dimension"""
    dimension: str
    prompt: str
    weight: float = 1.0


class Metric(BaseModel):
    """Metric definition for scoring"""
    metric_id: str
    score_range: List[float] = [0, 10]
    scoring_guidelines: Dict[str, str] = {}


class Criteria(BaseModel):
    """Criteria for pass/fail evaluation"""
    dimension: str
    pass_threshold: float = 8.0
    fatal_issues: List[str] = []
    auto_fail: bool = False
    banned_patterns: List[str] = []


class EvaluationSuite(BaseModel):
    """Complete evaluation suite configuration"""
    suite_id: str
    name: str
    master_prompt: str
    sub_prompts: List[SubPrompt]
    metrics: List[Metric]
    criteria: List[Criteria]


class PromptLoader:
    """Loads and manages evaluation suite configurations"""
    
    def __init__(self, config_path: str = "config/default_eval_suite.yaml"):
        self.config_path = Path(config_path)
        self._suite: Optional[EvaluationSuite] = None
    
    def load(self) -> EvaluationSuite:
        """Load evaluation suite from YAML file"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Evaluation suite config not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            config_data = yaml.safe_load(f)
        
        # Parse sub-prompts
        sub_prompts = []
        for sub_prompt_data in config_data.get("sub_prompts", []):
            sub_prompts.append(SubPrompt(**sub_prompt_data))
        
        # Parse metrics
        metrics = []
        for metric_data in config_data.get("metrics", []):
            metrics.append(Metric(**metric_data))
        
        # Parse criteria
        criteria = []
        for criteria_data in config_data.get("criteria", []):
            criteria.append(Criteria(**criteria_data))
        
        suite = EvaluationSuite(
            suite_id=config_data.get("suite_id", "default"),
            name=config_data.get("name", "Default Evaluation Suite"),
            master_prompt=config_data.get("master_prompt", ""),
            sub_prompts=sub_prompts,
            metrics=metrics,
            criteria=criteria
        )
        
        self._suite = suite
        return suite
    
    def get_suite(self) -> EvaluationSuite:
        """Get loaded evaluation suite (loads if not already loaded)"""
        if self._suite is None:
            return self.load()
        return self._suite

