# Conflurest

A modern, fluent Python library for programmatically creating Confluence Cloud pages using the Atlassian Document Format (ADF).

## Installation

```bash
pip install conflurest
```

## Quick Start

### Creating a Page Document

Conflurest uses a fluent API to build pages without writing nested JSON.

```python
from conflurest import Page, Status

page = Page(title="Project Report")

# Add headings and paragraphs
page.add_heading("Q1 Overview")
page.add_paragraph("This report summarizes the Q1 results.") \
    .add_text(" (Draft)", bold=True, color="red")

# Add a table
table = page.add_table(headers=["User", "Status"])

# Add rows
row = table.add_row()
row.add_cell("Alice")
row.add_cell().add_child(Status("SUCCESS", color="green"))

row_b = table.add_row()
row_b.add_cell("Bob")
row_b.add_cell().add_child(Status("FAILED", color="red"))

# Add a code block
page.add_code_block("print('Hello World')", language="python")

# Get ADF JSON
print(page.to_adf())
```

### Publishing to Confluence

Use the `ConfluenceClient` to publish pages. It handles "smart" updates (idempotency) automatically.

```python
from conflurest import ConfluenceClient

client = ConfluenceClient(
    base_url="https://your-domain.atlassian.net",
    email="user@example.com",
    api_token="YOUR_API_TOKEN"
)

# Creates the page if it doesn't exist, or updates it (with a new version) if it does.
client.publish_page(
    space_key="YOUR_SPACE_KEY", 
    title="Project Report", 
    page=page
)
```

## Features

- **Fluent Interface**: Method chaining for easy document composition.
- **Rich Elements**: Support for Tables, Code Blocks, Status lozenges, Dates, and more.
- **Type Safety**: Built with strict typing in mind.
- **Smart Publishing**: `publish_page` handles creation vs updates logic automatically.
