import json
from datetime import datetime
from collections import Counter

def load_data(filename="millionday_data.json"):
    with open(filename, 'r') as f:
        return json.load(f)

def calculate_stats(data):
    # Total numbers range 1-55
    all_numbers = list(range(1, 56))
    
    # 1. Global Frequency
    frequency = Counter()
    for draw in data:
        frequency.update(draw['numbers'])
        
    # 2. Current Delay (Ritardo)
    # Iterate backwards to find last appearance
    delays = {n: 0 for n in all_numbers}
    last_seen = {n: None for n in all_numbers}
    
    total_draws = len(data)
    
    for idx, draw in enumerate(data):
        for n in draw['numbers']:
            last_seen[n] = idx
            
    # Calculate delay relative to the last draw index
    for n in all_numbers:
        if last_seen[n] is not None:
            delays[n] = (total_draws - 1) - last_seen[n]
        else:
            delays[n] = total_draws # Never seen

    # 3. "Hot" numbers (Frequency in last 50 draws)
    hot_freq = Counter()
    recent_data = data[-50:] if len(data) >= 50 else data
    for draw in recent_data:
        hot_freq.update(draw['numbers'])

    return frequency, delays, hot_freq

def analyze_spy_numbers(data):
    """
    Analyzes 'Spy Numbers': finding which numbers frequently appear 
    in the draw IMMEDIATELY following a specific number.
    Returns: dict { spy_number: Counter({followed_by_number: count}) }
    """
    spy_map = {n: Counter() for n in range(1, 56)}
    
    # Iterate through data, stopping at second to last
    for i in range(len(data) - 1):
        current_draw = data[i]['numbers']
        next_draw = data[i+1]['numbers']
        
        for num in current_draw:
            spy_map[num].update(next_draw)
            
    return spy_map

import itertools

def generate_predictions(frequency, delays, hot_freq, spy_map=None, last_draw_numbers=None, method="classic"):
    sorted_delays = sorted(delays.items(), key=lambda x: x[1], reverse=True)
    top_delays = [n for n, d in sorted_delays[:5]]
    
    most_common_recent = hot_freq.most_common(5)
    top_hot = [n for n, c in most_common_recent]
    
    # Calculate Spy Bonuses
    spy_bonus = Counter()
    if spy_map and last_draw_numbers:
        for n in last_draw_numbers:
            # Get the top 3 numbers that usually follow 'n'
            followers = spy_map[n].most_common(5)
            for f_num, count in followers:
                # Add bonus proportional to frequency
                spy_bonus[f_num] += (count * 0.5) # Weight tuning needed

    # Base Scoring for all methods
    scores = {}
    for n in range(1, 56):
        d = delays.get(n, 0)
        hf = hot_freq.get(n, 0)
        sb = spy_bonus.get(n, 0)
        
        # Weighting: Delay * 1 + Recent Freq * 5 + Spy Bonus * 2
        score = (d * 1.0) + (hf * 5.0) + (sb * 2.0)
        scores[n] = score
        
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    
    col1, col2, col3 = [], [], []

    if method == "smart":
        # --- SMART FILTERING (Combinatorial) ---
        candidates = [n for n, s in sorted_scores[:25]]
        valid_combos = []
        
        for combo in itertools.combinations(candidates, 5):
            # 1. Sum Filter (120-170)
            s = sum(combo)
            if not (120 <= s <= 170): continue
            # 2. Odd/Even Balance (Avoid 0-5 or 5-0)
            odds = sum(1 for n in combo if n % 2 != 0)
            if odds == 0 or odds == 5: continue
            
            combo_score = sum(scores[n] for n in combo)
            valid_combos.append((combo, combo_score))
            
        valid_combos.sort(key=lambda x: x[1], reverse=True)
        
        if len(valid_combos) >= 3:
            col1 = list(valid_combos[0][0])
            col2 = list(valid_combos[1][0])
            # Diversity check for 3rd col
            col3 = list(valid_combos[2][0])
            for c, s in valid_combos[2:]:
                 shared = len(set(c).intersection(set(col1)))
                 if shared < 3:
                     col3 = list(c)
                     break
        else:
            # Fallback if filters are too strict
            method = "classic" # Trigger fallback below
            
    if method == "classic":
        # --- CLASSIC BALANCED (Slicing Top 15) ---
        # Simple, robust, worked better for user.
        top_15 = [n for n, s in sorted_scores[:15]]
        col1 = top_15[0:5]
        col2 = top_15[5:10]
        col3 = top_15[10:15]
    
    return {
        "Ritardatari": top_delays,
        "Frequenti": top_hot,
        "Colonna 1 (Top Score)": col1,
        "Colonna 2 (High Score)": col2,
        "Colonna 3 (Medium Score)": col3,
        "Scores": scores
    }

def main():
    try:
        data = load_data()
        
        freq, delays, hot_freq = calculate_stats(data)
        spy_map = analyze_spy_numbers(data)
        last_draw_nums = data[-1]['numbers']
        
        preds = generate_predictions(freq, delays, hot_freq, spy_map, last_draw_nums)
        
        print("\n=== GENERAZIONE 3 COLONNE (METODO STATISTICO + SPIE) ===")
        print("Queste 3 colonne coprono i 15 numeri con il punteggio statistico migliore (Mix Frequenza/Ritardo)")
        
        print(f"\nCOLONNA 1 (I Migliori): {preds['Colonna 1 (Top Score)']}")
        print(f"COLONNA 2 (Le Alternative): {preds['Colonna 2 (High Score)']}")
        print(f"COLONNA 3 (Le Coperture): {preds['Colonna 3 (Medium Score)']}")

        with open("report_colonne.md", "w", encoding="utf-8") as f:
            f.write("# 3 COLONNE CONSIGLIATE MILLION DAY\n\n")
            f.write("Basate su un algoritmo che pesa sia il ritardo che la frequenza recente. Queste colonne coprono i **top 15 numeri** più probabili statisticamente.\n\n")
            f.write(f"**Data ultima estrazione:** {data[-1]['date']} (Estrazione n.{data[-1]['draw_num']})\n")
            f.write(f"**Totale estrazioni analizzate:** {len(data)}\n\n")
            
            f.write("### 🥇 COLONNA 1 (I Top 5)\n")
            f.write(f"> **`{' - '.join(map(str, preds['Colonna 1 (Top Score)']))}`**\n\n")
            
            f.write("### 🥈 COLONNA 2 (Le Alternative Forti)\n")
            f.write(f"> **`{' - '.join(map(str, preds['Colonna 2 (High Score)']))}`**\n\n")
            
            f.write("### 🥉 COLONNA 3 (Le Coperture Strategiche)\n")
            f.write(f"> **`{' - '.join(map(str, preds['Colonna 3 (Medium Score)']))}`**\n\n")

    except FileNotFoundError:
        print("Error: millionday_data.json not found.")

if __name__ == "__main__":
    main()
