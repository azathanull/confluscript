import sys
import os
import json

# Add src to path to simulate installed package
sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))

from conflurest import Page, ConfluenceClient, Status

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_env_or_prompt(key: str, prompt: str, secure: bool = False):
    val = os.environ.get(key)
    if val:
        return val
    if secure:
        import getpass
        return getpass.getpass(f"{prompt}: ")
    return input(f"{prompt}: ")

def main():
    print("=== Conflurest Interactive CLI ===")
    
    url = get_env_or_prompt("CONFLUENCE_URL", "Confluence Base URL (e.g. https://domain.atlassian.net)")
    email = get_env_or_prompt("CONFLUENCE_EMAIL", "Email")
    token = get_env_or_prompt("CONFLUENCE_TOKEN", "API Token", secure=True)
    space_key = get_env_or_prompt("CONFLUENCE_SPACE_KEY", "Target Space Key")
    
    client = ConfluenceClient(url, email, token)
    
    title = input("\nEnter Page Title: ")
    page = Page(title=title)
    
    while True:
        print(f"\nCurrent Page: {title}")
        print("-" * 30)
        print("1. Add Heading")
        print("2. Add Paragraph")
        print("3. Add Code Block")
        print("4. Add Table (Simple)")
        print("0. Publish & Exit")
        print("-" * 30)
        
        choice = input("Select an option: ")
        
        if choice == "1":
            text = input("Heading Text: ")
            level = int(input("Level (1-6): ") or 1)
            page.add_heading(text, level=level)
            print("Heading added.")
            
        elif choice == "2":
            text = input("Paragraph Text: ")
            bold = input("Bold? (y/n): ").lower() == 'y'
            color = input("Color (e.g. red, green, or enter for none): ")
            page.add_paragraph().add_text(text, bold=bold, color=color if color else None)
            print("Paragraph added.")
            
        elif choice == "3":
            code = input("Enter Code: ")
            lang = input("Language (python, text, javascript...): ")
            page.add_code_block(code, language=lang)
            print("Code block added.")
            
        elif choice == "4":
            headers_in = input("Enter headers (comma separated): ")
            headers = [h.strip() for h in headers_in.split(",")]
            table = page.add_table(headers=headers)
            
            while True:
                row_in = input("Enter row values (comma separated, or enter to finish table): ")
                if not row_in:
                    break
                # Simple text cells for now
                cells = [c.strip() for c in row_in.split(",")]
                table.add_row(cells=cells)
            print("Table added.")
            
        elif choice == "0":
            print("\nPreview ADF:")
            print(json.dumps(page.to_adf(), indent=2))
            confirm = input("\nPublish this page? (y/n): ")
            if confirm.lower() == 'y':
                try:
                    result = client.publish_page(space_key, title, page)
                    print("\n✅ SUCCESS! Page Published.")
                    print(f"ID: {result.get('id')}")
                    print(f"Version: {result.get('version', {}).get('number')}")
                    base = url.rstrip('/')
                    print(f"Link: {base}/wiki/spaces/{space_key}/pages/{result.get('id')}")
                except Exception as e:
                    print(f"\n❌ ERROR: {e}")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
