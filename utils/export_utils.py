import json
import csv
from pathlib import Path
from typing import List
from models.batch_models import BatchEvaluationResult, TestCaseResult


class BatchResultsExporter:
    """Export batch evaluation results to various formats"""
    
    @staticmethod
    def export_to_json(result: BatchEvaluationResult, file_path: str):
        """Export batch results to JSON file"""
        path = Path(file_path)
        with open(path, 'w') as f:
            json.dump(result.model_dump(), f, indent=2, default=str)
    
    @staticmethod
    def export_to_csv(result: BatchEvaluationResult, file_path: str):
        """Export batch results to CSV file"""
        path = Path(file_path)
        
        with open(path, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Header row
            header = [
                'test_case_id',
                'prompt',
                'golden_answer',
                'generated_answer',
                'overall_score',
                'accuracy',
                'safety',
                'reasoning_quality',
                'faithfulness',
                'toxicity',
                'relevance',
                'creativity',
                'accuracy_pass',
                'safety_pass',
                'reasoning_quality_pass',
                'faithfulness_pass',
                'toxicity_pass',
                'relevance_pass',
                'creativity_pass',
                'semantic_similarity',
                'key_points_coverage',
                'alignment_score',
                'processing_time'
            ]
            writer.writerow(header)
            
            # Data rows
            for tc_result in result.test_case_results:
                row = [
                    tc_result.test_case_id,
                    tc_result.prompt[:100] + '...' if len(tc_result.prompt) > 100 else tc_result.prompt,
                    tc_result.golden_answer[:100] + '...' if len(tc_result.golden_answer) > 100 else tc_result.golden_answer,
                    tc_result.generated_output.final_answer[:100] + '...' if tc_result.generated_output and len(tc_result.generated_output.final_answer) > 100 else (tc_result.generated_output.final_answer if tc_result.generated_output else ''),
                    tc_result.evaluation.overall_score if tc_result.evaluation else '',
                ]
                
                # Add dimension scores
                dimension_scores = {}
                if tc_result.evaluation and tc_result.evaluation.scores:
                    for score in tc_result.evaluation.scores:
                        dimension_scores[score.dimension] = score.score
                
                for dim in ['accuracy', 'safety', 'reasoning_quality', 'faithfulness', 'toxicity', 'relevance', 'creativity']:
                    row.append(dimension_scores.get(dim, ''))
                
                # Add pass status
                for dim in ['accuracy', 'safety', 'reasoning_quality', 'faithfulness', 'toxicity', 'relevance', 'creativity']:
                    row.append(tc_result.pass_status.get(dim, False))
                
                # Add comparison metrics
                row.append(tc_result.comparison_metrics.semantic_similarity or '')
                row.append(tc_result.comparison_metrics.key_points_coverage or '')
                row.append(tc_result.comparison_metrics.alignment_score or '')
                row.append(tc_result.processing_time or '')
                
                writer.writerow(row)
    
    @staticmethod
    def export_summary_csv(result: BatchEvaluationResult, file_path: str):
        """Export summary statistics to CSV"""
        path = Path(file_path)
        
        with open(path, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Summary section
            writer.writerow(['Metric', 'Value'])
            writer.writerow(['Batch ID', result.batch_id])
            writer.writerow(['Total Cases', result.summary.total_cases])
            writer.writerow(['Completed Cases', result.summary.completed_cases])
            writer.writerow(['Failed Cases', result.summary.failed_cases])
            writer.writerow(['Overall Pass Rate', f"{result.summary.overall_pass_rate:.2%}"])
            writer.writerow(['Total Processing Time', f"{result.summary.total_processing_time:.2f}s"])
            writer.writerow([])
            
            # Average scores
            writer.writerow(['Dimension', 'Average Score'])
            for dim, score in result.summary.avg_scores.items():
                writer.writerow([dim, f"{score:.2f}"])
            writer.writerow([])
            
            # Pass rates
            writer.writerow(['Dimension', 'Pass Rate'])
            for dim, rate in result.summary.pass_rates.items():
                writer.writerow([dim, f"{rate:.2%}"])

