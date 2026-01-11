from pypdf import PdfReader

def explore(filename, output_file):
    try:
        reader = PdfReader(filename)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"--- Exploring {filename} ---\n")
            f.write(f"Total pages: {len(reader.pages)}\n")
            page = reader.pages[0]
            text = page.extract_text()
            f.write("--- First Page Lines ---\n")
            lines = text.split('\n')
            for i, line in enumerate(lines[:50]): # First 50 lines
                f.write(f"{i}: {line}\n")
            f.write("--------------------------\n")
            # Also dump raw text just in case lines are weird
            f.write("--- Raw Text Start ---\n")
            f.write(text[:2000])
            f.write("\n--- Raw Text End ---\n")
        print(f"Output written to {output_file}")
    except Exception as e:
        print(f"Error reading {filename}: {e}")

explore("2025.pdf", "structure_log.txt")
