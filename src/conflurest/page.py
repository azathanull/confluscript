from typing import Optional, List
from .base import ConfluenceNode
from .elements import Paragraph, Heading
from .tables import Table
from .rich_media import CodeBlock, Status, Date, Rule, BlockQuote

class Page:
    """Represents a Confluence Page Document."""
    
    def __init__(self, title: str):
        self.title = title
        self.version = {"number": 1}
        self.type = "page"
        # The root of a Confluence doc is usually a 'doc' node.
        self.root = ConfluenceNode("doc", attrs={"version": 1})

    def add_paragraph(self, text: str = "", **kwargs) -> 'Paragraph':
        """Adds a paragraph to the page and returns the paragraph for chaining."""
        p = Paragraph()
        if text:
            p.add_text(text, **kwargs)
        self.root.add_child(p)
        return p

    def add_heading(self, text: str, level: int = 1) -> 'Heading':
        """Adds a heading to the page."""
        h = Heading(level, text)
        self.root.add_child(h)
        return h

    def add_table(self, headers: Optional[List[str]] = None) -> 'Table':
        t = Table()
        if headers:
            t.add_header_row(headers)
        self.root.add_child(t)
        return t

    def add_code_block(self, code: str, language: str = "text") -> 'CodeBlock':
        cb = CodeBlock(code, language)
        self.root.add_child(cb)
        return cb
    
    def add_rule(self) -> 'Rule':
        r = Rule()
        self.root.add_child(r)
        return r

    def add(self, node: ConfluenceNode) -> 'Page':
        """Adds a generic node to the page."""
        self.root.add_child(node)
        return self

    def to_adf(self) -> dict:
        """Returns the ADF structure for the page body."""
        data = self.root.to_json()
        # "doc" nodes in ADF have "version" at the top level, not in attrs
        if self.root.type_name == "doc":
             data["version"] = self.root.attrs.get("version", 1)
             if "attrs" in data:
                 data["attrs"].pop("version", None)
                 if not data["attrs"]:
                     del data["attrs"]
        return data
