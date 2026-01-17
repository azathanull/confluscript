import unittest
from unittest.mock import MagicMock, patch
import sys
import os
import io

# Mock requests module if not installed
sys.modules['requests'] = MagicMock()

# Import the CLI module (will mock inputs)
sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))

# Add examples to path
sys.path.append(os.path.dirname(__file__))

# Import the cli module directly
import interactive_cli as cli

class TestInteractiveCLI(unittest.TestCase):
    
    @patch('builtins.input')
    @patch('getpass.getpass')
    @patch('interactive_cli.ConfluenceClient')
    def test_cli_flow(self, mock_client_cls, mock_getpass, mock_input):
        # Configure mocks
        mock_client = mock_client_cls.return_value
        mock_client.publish_page.return_value = {"id": "12345", "version": {"number": 1}}
        
        # Simulate inputs
        # 1. Env vars missing, so it prompts:
        # URL, Email, Token, SpaceID, Title
        # 2. Menu loop:
        # [1] Heading -> "My Heading", "1"
        # [0] Publish -> "y"
        
        inputs = [
            "https://test.atlassian.net", # URL
            "test@example.com",           # Email
            # Token is via getpass
            "DS",                         # SpaceKey
            "My Interactive Page",        # Title
            "1",                          # Add Heading
            "Welcome",                    # Heading Text
            "1",                          # Level
            "0",                          # Publish
            "y"                           # Confirm
        ]
        
        mock_input.side_effect = inputs
        mock_getpass.return_value = "secret_token"
        
        # Capture stdout to verify printed output
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        try:
            cli.main()
        finally:
            sys.stdout = sys.__stdout__ # Reset stdout
            
        output = captured_output.getvalue()
        
        # Verification
        self.assertIn("My Interactive Page", output)
        self.assertIn("Heading added.", output)
        self.assertIn("SUCCESS! Page Published.", output)
        
        # Verify client called correctly
        mock_client_cls.assert_called_with("https://test.atlassian.net", "test@example.com", "secret_token")
        mock_client.publish_page.assert_called()
        args, kwargs = mock_client.publish_page.call_args
        self.assertEqual(args[0], "DS") # SpaceKey
        self.assertEqual(args[1], "My Interactive Page") # Title
        
if __name__ == '__main__':
    unittest.main()
