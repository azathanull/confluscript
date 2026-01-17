from typing import List, Union, Optional
from .base import ConfluenceNode
from .elements import Paragraph, Text

class TableCell(ConfluenceNode):
    """A table cell (td)."""
    
    def __init__(self, background: Optional[str] = None):
        attrs = {}
        if background:
            attrs["background"] = background
        super().__init__("tableCell", attrs=attrs if attrs else None)
        
    def add_paragraph(self, text: str = "") -> 'Paragraph':
        p = Paragraph()
        if text:
            p.add_text(text)
        self.add_child(p)
        return p

class TableHeader(ConfluenceNode):
    """A table header cell (th)."""
    
    def __init__(self, background: Optional[str] = None):
        attrs = {}
        if background:
            attrs["background"] = background
        super().__init__("tableHeader", attrs=attrs if attrs else None)

    def add_paragraph(self, text: str = "") -> 'Paragraph':
        p = Paragraph()
        if text:
            p.add_text(text, bold=True) # Headers are usually bold
        self.add_child(p)
        return p

class TableRow(ConfluenceNode):
    """A table row (tr)."""
    
    def __init__(self):
        super().__init__("tableRow")
        
    def add_cell(self, text: str = "") -> 'TableCell':
        cell = TableCell()
        cell.add_paragraph(text)
        self.add_child(cell)
        return cell
        
    def add_header(self, text: str = "") -> 'TableHeader':
        header = TableHeader()
        header.add_paragraph(text)
        self.add_child(header)
        return header

class Table(ConfluenceNode):
    """A table."""
    
    def __init__(self, width: Optional[int] = None):
        attrs = {}
        if width:
            attrs["width"] = width
            attrs["layout"] = "default"
        else:
             attrs["layout"] = "default" # layout is required by ADF for some versions
        super().__init__("table", attrs=attrs)
        
    def add_row(self, cells: List[str] = None) -> 'TableRow':
        """Adds a row. If cells is provided, creates simple text cells."""
        row = TableRow()
        if cells:
            for text in cells:
                row.add_cell(text)
        self.add_child(row)
        return row

    def add_header_row(self, headers: List[str]) -> 'TableRow':
        """Adds a header row."""
        row = TableRow()
        for text in headers:
            row.add_header(text)
        self.add_child(row)
        return row
