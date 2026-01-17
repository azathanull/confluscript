import unittest
from unittest.mock import MagicMock
import json
import sys
import os

# Mock requests module if not installed
# Check if requests is really installed, if not mock it.
# If it IS installed, we still might want to mock it to avoid network calls, 
# but patching the real `requests` is better in that case.
# However, for consistency given previous issues, let's force mock it for this test script logic 
# assuming we control the environment for this script validation.
if 'requests' not in sys.modules:
    sys.modules['requests'] = MagicMock()

sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))

from conflurest.client import ConfluenceClient
from conflurest.page import Page

class TestConfluenceClient(unittest.TestCase):
    
    def setUp(self):
        self.client = ConfluenceClient("https://example.atlassian.net", "user@example.com", "token")
        self.page = Page("Test Page")
        self.page.add_paragraph("Hello")
        
        # Access the session mock directly
        self.session_mock = self.client.session

    def test_publish_creates_new_page(self):
        # Scenario: Page does not exist
        
        # Setup get response for finding space ID from Key
        mock_response_space_lookup = MagicMock()
        mock_response_space_lookup.status_code = 200
        mock_response_space_lookup.json.return_value = {"results": [{"id": "100"}]}

        # Setup get response for finding page
        mock_response_get_page = MagicMock()
        mock_response_get_page.status_code = 200
        mock_response_get_page.json.return_value = {"results": []}
        
        # Setup post response for creating page
        mock_response_post = MagicMock()
        mock_response_post.status_code = 200
        mock_response_post.json.return_value = {"id": "123", "title": "Test Page", "version": {"number": 1}}

        # Configure session calls side_effect
        # Sequence: GET spaces (lookup), GET pages (find), POST pages (create)
        self.session_mock.get.side_effect = [mock_response_space_lookup, mock_response_get_page]
        self.session_mock.post.return_value = mock_response_post

        self.client.publish_page(space_key="DS", title="Test Page", page=self.page)

        # Verify get space called
        self.session_mock.get.assert_any_call(
            "https://example.atlassian.net/wiki/api/v2/spaces",
            params={"keys": ["DS"], "limit": 1}
        )
        
        # Verify get page called
        self.session_mock.get.assert_any_call(
            "https://example.atlassian.net/wiki/api/v2/pages",
            params={"space-id": "100", "title": "Test Page", "limit": 1}
        )
        
        # Verify post called
        args, kwargs = self.session_mock.post.call_args
        self.assertEqual(kwargs['json']['title'], "Test Page")
        self.assertEqual(kwargs['json']['spaceId'], "100")
        
    def test_publish_updates_existing_page(self):
        # Scenario: Page exists with version 1
        
        # Lockup space
        mock_response_space_lookup = MagicMock()
        mock_response_space_lookup.status_code = 200
        mock_response_space_lookup.json.return_value = {"results": [{"id": "100"}]}

        mock_response_get_page = MagicMock()
        mock_response_get_page.status_code = 200
        mock_response_get_page.json.return_value = {
            "results": [{
                "id": "123", 
                "title": "Test Page",
                "version": {"number": 1}
            }]
        }
        
        mock_response_put = MagicMock()
        mock_response_put.status_code = 200
        mock_response_put.json.return_value = {"id": "123", "version": {"number": 2}}

        self.session_mock.get.side_effect = [mock_response_space_lookup, mock_response_get_page]
        self.session_mock.put.return_value = mock_response_put

        self.client.publish_page(space_key="DS", title="Test Page", page=self.page)

        # Verify update call
        args, kwargs = self.session_mock.put.call_args
        self.assertEqual(kwargs['json']['id'], "123")
        self.assertEqual(kwargs['json']['version']['number'], 2)

if __name__ == '__main__':
    unittest.main()
