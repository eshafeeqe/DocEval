import unittest
from unittest.mock import patch, MagicMock
import sys
import os
import json

# Add app directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../app')))

from evaluator import evaluate_quality

class TestEvaluator(unittest.TestCase):
    
    @patch('evaluator.completion')
    def test_evaluate_quality_success(self, mock_completion):
        # Mock LLM response
        mock_response = MagicMock()
        mock_content = json.dumps({"score": 5, "reasoning": "Perfect extraction."})
        mock_response.choices = [MagicMock(message=MagicMock(content=mock_content))]
        mock_completion.return_value = mock_response

        result = evaluate_quality("# Title\nContent")
        
        self.assertEqual(result['score'], 5)
        self.assertEqual(result['reasoning'], "Perfect extraction.")
        mock_completion.assert_called_once()

    @patch('evaluator.completion')
    def test_evaluate_quality_json_failure(self, mock_completion):
        # Mock bad JSON response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock(message=MagicMock(content="Not JSON"))]
        mock_completion.return_value = mock_response

        result = evaluate_quality("bad")
        
        self.assertEqual(result['score'], 0)
        self.assertIn("Failed to parse", result['reasoning'])

if __name__ == '__main__':
    unittest.main()
