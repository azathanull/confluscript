import json
import sys
import os

# Ensure we can import from src
sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))

from conflurest.page import Page
from conflurest.rich_media import Status

def main():
    page = Page(title="Project Report")
    
    # Fluent API test
    page.add_heading("Q1 Overview", level=1)
    
    page.add_paragraph("Here is the data:") \
        .add_text(" Important update", bold=True, color="red")
        
    # Table test
    table = page.add_table(headers=["User", "Status"])
    row = table.add_row()
    row.add_cell("Alice")
    # Adding a separate cell for status
    status_cell = row.add_cell() # Creates a cell with an empty paragraph
    # We want to add status TO that paragraph, or creating a new paragraph with status?
    # Status is inline. It should go into the paragraph.
    # Let's inspect how add_cell works. It returns the Cell. The Cell has a Paragraph child.
    # We need to access that paragraph or add a new one.
    # Let's modify add_cell to properly support returning the paragraph or we manually manage it.
    # For now, let's just make a new Paragraph and add Status to it, or append to the existing one.
    # But wait, add_cell() already adds an empty paragraph.
    
    # Better approach:
    # let's modify the example to be more rigorous or modify the library to be more helpful.
    # Let's simple get the last child (the paragraph) and add status to it.
    status_cell.content[0].add_child(Status("SUCCESS", color="green"))

    page.add_code_block("console.log('Hello');", language="javascript")
    
    adf = page.to_adf()
    print(json.dumps(adf, indent=2))
    
    # Simple validation assertions
    assert adf["type"] == "doc"
    assert adf["version"] == 1
    assert len(adf["content"]) == 4 # Heading, Paragraph, Table, CodeBlock
    assert adf["content"][0]["type"] == "heading"
    assert adf["content"][1]["type"] == "paragraph"
    assert adf["content"][1]["content"][1]["marks"][0]["type"] == "strong"
    
    print("\n✅ Verification Successful!")

if __name__ == "__main__":
    main()
