import requests
import json
import os
from datetime import datetime

DATA_FILE = "millionday_data.json"
URL_2026 = "https://www.lottologia.com/millionday/archivio-estrazioni/?as=TXT&year=2026"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []

def save_data(data):
    # Sort by date and time
    data.sort(key=lambda x: (x['date'], x['time']))
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def fetch_and_update():
    print(f"Fetching data from {URL_2026}...")
    try:
        response = requests.get(URL_2026)
        response.raise_for_status()
        text_content = response.text
        
        lines = text_content.splitlines()
        
        current_data = load_data()
        # Create a set of unique IDs (date+time) to avoid duplicates
        existing_ids = {f"{d['date']}_{d['time']}" for d in current_data}
        
        new_draws_count = 0
        
        for line in lines:
            line = line.strip()
            # Skip header or empty lines
            if not line or "Data" in line or "Lottologia" in line or "Archivio" in line:
                continue
                
            # Expected format based on observation:
            # 2026-01-10/02 20.30\t18\t34\t43\t50\t52\t\t15.29.33.38.39
            # It seems tab separated.
            
            parts = line.split() # Split by whitespace (tabs or spaces)
            
            # We need at least Date/Time (1 part that looks like 2026-01-10/02) and Time (20.30)
            # Actually, split() might split the date/time string '2026-01-10/02' and '20.30'
            
            if len(parts) >= 7:
                # 0: 2026-01-10/02
                # 1: 20.30
                # 2-6: Main numbers
                # 7: Extra numbers (string with dots) or empty
                
                raw_date_part = parts[0] # 2026-01-10/02
                time = parts[1] # 20.30
                
                # Check format
                if '/' in raw_date_part:
                     date = raw_date_part.split('/')[0]
                     draw_num = raw_date_part.split('/')[1]
                else:
                    # Fallback if format is different
                    date = raw_date_part
                    draw_num = "01" 
                    
                main_nums = [int(p) for p in parts[2:7]]
                
                extra_nums = []
                # Sometimes extra nums is the last part
                # The line format might be messy.
                # Let's look for the part with dots.
                for p in parts[7:]:
                    if '.' in p:
                        try:
                            extra_nums = [int(n) for n in p.split('.')]
                            break
                        except:
                            pass
                            
                draw_id = f"{date}_{time}"
                
                if draw_id not in existing_ids:
                    new_entry = {
                        "date": date,
                        "draw_num": draw_num,
                        "time": time,
                        "numbers": main_nums,
                        "extra": extra_nums
                    }
                    current_data.append(new_entry)
                    existing_ids.add(draw_id)
                    new_draws_count += 1
                    print(f"New draw found: {date} {time}")

        if new_draws_count > 0:
            save_data(current_data)
            print(f"Successfully added {new_draws_count} new draws.")
        else:
            print("No new draws found.")
            
        return new_draws_count

    except Exception as e:
        print(f"Error fetching data: {e}")
        return 0

if __name__ == "__main__":
    fetch_and_update()
