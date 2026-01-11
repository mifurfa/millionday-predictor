import os
import re
import json
from pypdf import PdfReader

def extract_from_pdf(filename):
    print(f"Processing {filename}...")
    draws = []
    try:
        reader = PdfReader(filename)
        for page in reader.pages:
            text = page.extract_text()
            lines = text.split('\n')
            for line in lines:
                # Regex for: Date/Draw Time Pairs Extra
                # Example: 2025-12-31/02 20.30 13 22 25 26 40 09.15.23.34.55
                # Note: Extra numbers might be missing in older years.
                
                # Pattern Breakdown:
                # (\d{4}-\d{2}-\d{2}): Date
                # [/](\d+): Draw Num (after slash)
                # \s+(\d{2}\.\d{2}): Time (e.g. 20.30)
                # \s+((?:\d{2}\s+){4}\d{2}): 5 Main numbers separated by space
                # (?:\s+((?:\d{2}\.|(?:\d{2}$)){4}\d{2}))?: Optional Extra numbers (dot separated)
                
                match = re.search(r'(\d{4}-\d{2}-\d{2})(?:/(\d+))?\s+(\d{2}\.\d{2})\s+((?:\d{2}\s+){4}\d{2})(?:\s+((?:\d{2}[.]){4}\d{2}))?', line)
                
                if match:
                    date = match.group(1)
                    draw_num = match.group(2) if match.group(2) else "01" # Default to 01 if missing
                    time = match.group(3)
                    main_nums_str = match.group(4)
                    extra_nums_str = match.group(5)
                    
                    main_nums = [int(n) for n in main_nums_str.split()]
                    
                    extra_nums = []
                    if extra_nums_str:
                        extra_nums = [int(n) for n in extra_nums_str.replace('.', ' ').split()]
                        
                    draw_entry = {
                        "date": date,
                        "draw_num": draw_num, # String
                        "time": time,
                        "numbers": main_nums,
                        "extra": extra_nums
                    }
                    draws.append(draw_entry)
                # else:
                #    print(f"Skipped: {line}") # Debug
    except Exception as e:
        print(f"Error reading {filename}: {e}")
    
    return draws

def main():
    all_data = []
    # Files 2018.pdf to 2026.pdf
    # Sort them to be chronological if possible, but the loop is fine
    files = [f"{year}.pdf" for year in range(2018, 2027)]
    
    for f in files:
        if os.path.exists(f):
            data = extract_from_pdf(f)
            print(f"Extracted {len(data)} draws from {f}")
            all_data.extend(data)
        else:
            print(f"File {f} not found.")

    # Sort by date and time
    all_data.sort(key=lambda x: (x['date'], x['time']))
    
    output_file = "millionday_data.json"
    with open(output_file, 'w') as f:
        json.dump(all_data, f, indent=4)
        
    print(f"Total draws extracted: {len(all_data)}")
    print(f"Saved to {output_file}")

if __name__ == "__main__":
    main()
