
import requests
import re

url = "https://www.lottologia.com/millionday/estrazione/"
try:
    resp = requests.get(url)
    resp.raise_for_status()
    content = resp.text
    
    # regex for 5 numbers: e.g. >10< ... >20< or just 10 20 30 40 50
    # Look for table cells or divs
    # Pattern: >(1..55)< ...
    
    # Let's find any sequence of 5 numbers
    # We look for something like: number">12</span> or <td>12</td>
    
    print("Searching for number patterns...")
    
    # Pattern for numbers in HTML tags
    matches = re.findall(r'>\s*(\d{1,2})\s*<', content)
    
    # Filter potential candidates (1-55)
    candidates = [m for m in matches if m.isdigit() and 1 <= int(m) <= 55]
    
    print(f"Found {len(candidates)} number candidates in tags.")
    print(candidates[:50]) # Show first 50
    
    # Look for specific context "Estrazione del"
    match_ctx = re.search(r"Estrazione del .*?(\d{4})", content)
    if match_ctx:
        print(f"Context found: {match_ctx.group(0)}")
        start = match_ctx.start()
        print(content[start:start+1000])

except Exception as e:
    print(e)
