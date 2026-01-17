from typing import List, Optional
from .base import ConfluenceNode

class Text(ConfluenceNode):
    """Represents a text node with optional formatting (marks)."""
    
    def __init__(self, text: str, bold: bool = False, italic: bool = False, 
                 color: Optional[str] = None, link: Optional[str] = None):
        super().__init__("text")
        self.text = text
        self._marks = []
        
        if bold:
            self._marks.append({"type": "strong"})
        if italic:
            self._marks.append({"type": "em"})
        if color:
            self._marks.append({"type": "textColor", "attrs": {"color": color}})
        if link:
            self._marks.append({"type": "link", "attrs": {"href": link}})

    def to_json(self):
        data = super().to_json()
        data["text"] = self.text  # Text nodes have a 'text' field directly
        if self._marks:
            data["marks"] = self._marks
        if "content" in data:
            del data["content"] # Text nodes shouldn't have content children usually
        return data

class Paragraph(ConfluenceNode):
    """A paragraph block."""
    
    def __init__(self):
        super().__init__("paragraph")

    def add_text(self, text: str, **kwargs) -> 'Paragraph':
        """Helper to add a text node easily."""
        self.add_child(Text(text, **kwargs))
        return self

class Heading(ConfluenceNode):
    """A heading block (h1-h6)."""
    
    def __init__(self, level: int, text: str = ""):
        if not (1 <= level <= 6):
            raise ValueError("Heading level must be between 1 and 6")
        super().__init__("heading", attrs={"level": level})
        if text:
            self.add_child(Text(text))

    def add_text(self, text: str, **kwargs) -> 'Heading':
        self.add_child(Text(text, **kwargs))
        return self
