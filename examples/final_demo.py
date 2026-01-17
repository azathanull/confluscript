from unittest.mock import MagicMock
import sys
import os
import json

# Mock requests for import
sys.modules['requests'] = MagicMock()

# Add src to path to simulate installed package
sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))

from conflurest import Page, Status

def main():
    print("Building page using conflurest...")
    
    page = Page(title="Final Demo")
    page.add_heading("It works!")
    
    table = page.add_table(headers=["Feature", "Status"])
    row = table.add_row()
    row.add_cell("Fluent API")
    row.add_cell().add_child(Status("DONE", color="green"))
    
    print(json.dumps(page.to_adf(), indent=2))
    print("\n✅ Final Demo Successful!")

if __name__ == "__main__":
    main()
