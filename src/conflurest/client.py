import json
import requests
from typing import Optional, Dict, Any
from .page import Page

class ConfluenceClient:
    """Client for interacting with Confluence Cloud REST API v2."""

    def __init__(self, base_url: str, email: str, api_token: str):
        self.base_url = base_url.rstrip('/')
        self.auth = (email, api_token)
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json"
        })

    def _get_api_url(self, endpoint: str) -> str:
        return f"{self.base_url}/wiki/api/v2/{endpoint}"

    def get_page_by_title(self, space_id: str, title: str) -> Optional[Dict[str, Any]]:
        """Finds a page by title in a specific space."""
        # v2 API often filters by generic params. 
        # Note: v2 uses IDs mostly. Searching by title/space might need CQL or specific query params.
        # For simplicity, we'll try to use the pages endpoint with filtering if supported, 
        # or fallback to CQL search if needed. v2 /pages supports 'title' and 'space-id'.
        url = self._get_api_url("pages")
        params = {
            "space-id": space_id,
            "title": title,
            "limit": 1
        }
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])
        if results:
            return results[0]
        return None

    def create_page(self, space_id: str, title: str, page: Page, parent_id: Optional[str] = None) -> Dict[str, Any]:
        """Creates a new page."""
        url = self._get_api_url("pages")
        
        adf_json = json.dumps(page.to_adf())
        
        payload = {
            "spaceId": space_id,
            "status": "current",
            "title": title,
            "body": {
                "representation": "atlas_doc_format",
                "value": adf_json
            }
        }
        if parent_id:
            payload["parentId"] = parent_id

        resp = self.session.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    def update_page(self, page_id: str, title: str, page: Page, version_number: int) -> Dict[str, Any]:
        """Updates an existing page."""
        url = self._get_api_url(f"pages/{page_id}")
        
        adf_json = json.dumps(page.to_adf())
        
        payload = {
            "id": page_id,
            "status": "current",
            "title": title,
            "body": {
                "representation": "atlas_doc_format",
                "value": adf_json
            },
            "version": {
                "number": version_number
            }
        }

        resp = self.session.put(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    def get_space_id(self, space_key: str) -> str:
        """Resolves a space key to a space ID."""
        url = self._get_api_url("spaces")
        params = {"keys": [space_key], "limit": 1}
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])
        if not results:
            # Fallback or error?
            # V2 API for spaces might behave differently, usually ?keys=KEY works.
            # If not found, raise error.
            raise ValueError(f"Space with key '{space_key}' not found.")
        return results[0]["id"]

    def publish_page(self, space_key: str, title: str, page: Page, parent_id: Optional[str] = None) -> Dict[str, Any]:
        """Idempotent publish: Creates or updates the page."""
        space_id = self.get_space_id(space_key)
        
        existing_page = self.get_page_by_title(space_id, title)
        
        if existing_page:
            page_id = existing_page["id"]
            # To update, we need the NEXT version number.
            # We need to fetch the current version number from existing_page.
            # v2 'pages' endpoint returns checks for 'version' field.
            current_version = existing_page.get("version", {}).get("number", 1)
            next_version = current_version + 1
            
            print(f"Updating page '{title}' (ID: {page_id}) to version {next_version}...")
            return self.update_page(page_id, title, page, next_version)
        else:
            print(f"Creating new page '{title}' in space {space_key} (ID: {space_id})...")
            return self.create_page(space_id, title, page, parent_id)
