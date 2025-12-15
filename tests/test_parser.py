import unittest
from unittest.mock import patch, MagicMock, mock_open
import sys
import os

# Add app directory to path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../app')))
from parser import parse_document


class TestParser(unittest.TestCase):

    @patch('parser.DocumentConverter')
    @patch('parser.open', new_callable=mock_open)
    @patch('parser.os.remove')
    @patch('parser.os.path.exists', return_value=True)
    def test_parse_success(self, mock_exists, mock_remove, mock_file, mock_converter_class):
        """Test successful PDF parsing"""
        # Mock the converter and result
        mock_converter = mock_converter_class.return_value
        mock_result = MagicMock()
        mock_result.document.export_to_markdown.return_value = "# Test Document\n\nThis is a test."
        mock_converter.convert.return_value = mock_result

        # Create mock file object
        mock_file_obj = MagicMock()
        mock_file_obj.read.return_value = b"fake pdf content"

        # Test parse_document
        result = parse_document(mock_file_obj, "test.pdf")

        # Assertions
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['parser_id'], 'docling_v1')
        self.assertIn('processing_time_sec', result)
        self.assertIn('content', result)
        self.assertEqual(result['content']['full_markdown'], "# Test Document\n\nThis is a test.")
        self.assertEqual(result['content']['tables'], [])
        self.assertEqual(result['content']['images'], [])

        # Verify converter was called
        mock_converter.convert.assert_called_once()

        # Verify temp file cleanup
        mock_remove.assert_called_once()

    @patch('parser.DocumentConverter')
    @patch('parser.open', new_callable=mock_open)
    @patch('parser.os.remove')
    @patch('parser.os.path.exists', return_value=True)
    def test_parse_error_handling(self, mock_exists, mock_remove, mock_file, mock_converter_class):
        """Test error handling during parsing"""
        # Mock converter to raise exception
        mock_converter = mock_converter_class.return_value
        mock_converter.convert.side_effect = Exception("Docling conversion failed")

        # Create mock file object
        mock_file_obj = MagicMock()

        # Test parse_document
        result = parse_document(mock_file_obj, "test.pdf")

        # Assertions
        self.assertEqual(result['status'], 'error')
        self.assertIn('detail', result)
        self.assertEqual(result['detail'], "Docling conversion failed")

        # Verify cleanup happened even after error
        mock_remove.assert_called_once()

    @patch('parser.DocumentConverter')
    @patch('parser.open', new_callable=mock_open)
    @patch('parser.os.remove')
    @patch('parser.os.path.exists', return_value=True)
    def test_parse_response_format(self, mock_exists, mock_remove, mock_file, mock_converter_class):
        """Test that response format matches expected structure"""
        # Mock the converter
        mock_converter = mock_converter_class.return_value
        mock_result = MagicMock()
        mock_result.document.export_to_markdown.return_value = "Content"
        mock_converter.convert.return_value = mock_result

        # Create mock file object
        mock_file_obj = MagicMock()

        # Test parse_document
        result = parse_document(mock_file_obj, "document.pdf")

        # Verify response structure
        self.assertIsInstance(result, dict)
        self.assertIn('parser_id', result)
        self.assertIn('processing_time_sec', result)
        self.assertIn('status', result)
        self.assertIn('content', result)
        self.assertIsInstance(result['content'], dict)
        self.assertIn('full_markdown', result['content'])
        self.assertIn('tables', result['content'])
        self.assertIn('images', result['content'])


if __name__ == '__main__':
    unittest.main()
