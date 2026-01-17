import json
from typing import Dict, Any, List, Optional

class ConfluenceNode:
    """Base class for all Confluence Document nodes."""
    
    def __init__(self, type_name: str, attrs: Optional[Dict[str, Any]] = None):
        self.type_name = type_name
        self.attrs = attrs or {}
        self.content: List['ConfluenceNode'] = []

    def add_child(self, child: 'ConfluenceNode') -> 'ConfluenceNode':
        """Adds a child node and returns self for fluency."""
        self.content.append(child)
        return self

    def to_json(self) -> Dict[str, Any]:
        """Serializes the node to an ADF dictionary."""
        data = {"type": self.type_name}
        if self.attrs:
            data["attrs"] = self.attrs
        if self.content:
            data["content"] = [child.to_json() for child in self.content]
        return data

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} type={self.type_name}>"
