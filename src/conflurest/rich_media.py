from typing import Optional
from .base import ConfluenceNode
from .elements import Paragraph

class CodeBlock(ConfluenceNode):
    """A code block with optional language."""
    
    def __init__(self, code: str, language: Optional[str] = None):
        attrs = {}
        if language:
            attrs["language"] = language
        super().__init__("codeBlock", attrs=attrs)
        # Accessing the text directly isn't quite right for ADF, 
        # CodeBlock content is a text node.
        # But commonly in ADF codeBlock contains a text node with the code.
        text_node = ConfluenceNode("text")
        text_node.to_json = lambda: {"type": "text", "text": code} # Hacky override for simple text storage
        self.add_child(text_node)

class Status(ConfluenceNode):
    """A status lozenge."""
    
    COLORS = ["neutral", "purple", "blue", "red", "yellow", "green"]
    
    def __init__(self, text: str, color: str = "neutral"):
        if color not in self.COLORS:
            raise ValueError(f"Status color must be one of {self.COLORS}")
        super().__init__("status", attrs={"text": text, "color": color, "style": "subtle"})

class Date(ConfluenceNode):
    """A date lozenge."""
    
    def __init__(self, timestamp: int):
        # Timestamp is epoch milliseconds
        super().__init__("date", attrs={"timestamp": str(timestamp)})

class Rule(ConfluenceNode):
    """A horizontal rule."""
    
    def __init__(self):
        super().__init__("rule")

class BlockQuote(ConfluenceNode):
    """A blockquote section."""
    
    def __init__(self):
        super().__init__("blockquote")
        
    def add_paragraph(self, text: str = "", **kwargs) -> 'Paragraph':
        p = Paragraph()
        if text:
            p.add_text(text, **kwargs)
        self.add_child(p)
        return p
