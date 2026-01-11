import itertools
import pandas as pd

def generate_integral_system(numbers, k=5):
    """
    Generates all unique combinations of k numbers from the input list of numbers.
    Formula: nCk = n! / (k! * (n-k)!)
    """
    if len(numbers) < k:
        return []
    
    combos = list(itertools.combinations(numbers, k))
    return combos

def calculate_system_cost(num_columns, cost_per_column=1):
    return num_columns * cost_per_column

def get_system_stats(combos):
    return {
        "num_columns": len(combos),
        "numbers_involved": len(set(itertools.chain(*combos))) if combos else 0
    }

def normalize_number(n):
    """
    Ensures number is within 1-55 range for Million Day.
    """
    if n <= 0: return 1
    if n <= 55: return n
    # If > 55, subtract 55 until valid (or modulo)
    # Common Lotto rule: Fuori 90 (here Fuori 55)
    res = n % 55
    return 55 if res == 0 else res

def generate_birth_date_system(dates, scores={}):
    """
    dates: list of tuples (day, month, year)
    scores: dict of {number: score} from analyzer
    Returns: 4 Columns (lists of 5 numbers) optimized by score
    """
    extracted_nums = set()
    
    for d, m, y in dates:
        if d: extracted_nums.add(normalize_number(int(d)))
        if m: extracted_nums.add(normalize_number(int(m)))
        if y:
            y_str = str(y)
            if len(y_str) == 4:
                extracted_nums.add(normalize_number(int(y_str[2:])))
                extracted_nums.add(normalize_number(int(y)))
            else:
                extracted_nums.add(normalize_number(int(y)))
                
    date_numbers = sorted(list(extracted_nums))
    
    # 1. Expand Pool with Top AI Numbers (to ensure we have enough "glue" numbers)
    # We want a pool of at least ~15-20 numbers to generate good combos
    # We prioritize Date Numbers, then fill with Top Scored Numbers
    
    pool = set(date_numbers)
    
    # Get top scored numbers
    if scores:
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_ai = [n for n, s in sorted_scores]
        
        for n in top_ai:
            if len(pool) >= 18: break # Limit pool size to keep it manageable
            pool.add(n)
            
    pool = sorted(list(pool))
    
    # 2. Generate Combinations
    # If pool is small (<5), we can't do anything (should be covered by fill above)
    if len(pool) < 5: return []
    
    valid_combos = []
    
    # Generate combos (Itertools)
    for combo in itertools.combinations(pool, 5):
        # 3. Smart Filters (Sum & Even/Odd)
        s = sum(combo)
        if not (120 <= s <= 170): continue
        
        odds = sum(1 for n in combo if n % 2 != 0)
        if odds == 0 or odds == 5: continue
        
        # 4. Score Calculation
        # Base score from AI
        combo_score = sum(scores.get(n, 0) for n in combo)
        
        # Boost score if it contains Date Numbers (User Preference)
        # Give a massive bonus for every date number included
        date_hits = len(set(combo).intersection(set(date_numbers)))
        combo_score += (date_hits * 50) # Heavy weight to Date Numbers
        
        valid_combos.append((combo, combo_score))
        
    # Sort by Score
    valid_combos.sort(key=lambda x: x[1], reverse=True)
    
    # Pick Top 4 Distinct-ish
    # Using the same diversity logic as before
    final_cols = []
    if valid_combos:
        final_cols.append(list(valid_combos[0][0]))
        
        for c, s in valid_combos[1:]:
            if len(final_cols) >= 4: break
            
            # Check diversity against ALL selected columns
            is_diverse = True
            for existing in final_cols:
                shared = len(set(c).intersection(set(existing)))
                if shared >= 4: # If sharing 4 or 5 numbers, it's too similar
                    is_diverse = False
                    break
            
            if is_diverse:
                final_cols.append(list(c))
                
        # Fill if not enough diverse ones found
        idx = 1
        while len(final_cols) < 4 and idx < len(valid_combos):
             c = list(valid_combos[idx][0])
             if c not in final_cols:
                 final_cols.append(c)
             idx += 1
             
    return final_cols
    return final_cols

def generate_reduced_system(numbers, guarantee=3):
    """
    Generates an Orthogonal Reduced System (Covering Design).
    guarantee: 2 (Ambo), 3 (Terno), 4 (Quaterna).
    Ensures that if 5 winning numbers are within 'numbers', 
    at least one column will have 'guarantee' points.
    """
    if len(numbers) < 5:
        return []
    if len(numbers) == 5:
        return [tuple(numbers)]
        
    if guarantee >= 5:
        # Reduced G5 is just Integral
        return generate_integral_system(numbers)
    
    # 1. Identify all target tuples we need to cover (e.g. all triplets for G3)
    needed_combos = set(itertools.combinations(numbers, guarantee))
    
    # 2. Identify all possible columns (candidates)
    possible_cols = list(itertools.combinations(numbers, 5))
    
    system = []
    
    # Greedy Algorithm
    while needed_combos:
        best_col = None
        best_covered_tuples = set()
        max_cover_count = -1
        
        for col in possible_cols:
            # Determine which needed tuples are covered by this column
            # A column covers a tuple if the tuple is a subset of the column
            # Since we deal with combinations, we can generate all tuples of size 'guarantee' from 'col'
            tuples_in_col = set(itertools.combinations(col, guarantee))
            
            # Intersect with what we still need to cover
            covered = tuples_in_col.intersection(needed_combos)
            count = len(covered)
            
            if count > max_cover_count:
                max_cover_count = count
                best_col = col
                best_covered_tuples = covered
        
        if best_col is None or max_cover_count <= 0:
            break
            
        system.append(best_col)
        needed_combos -= best_covered_tuples
        
        # Optimization: Remove picked column from candidates
        possible_cols.remove(best_col)
        
    return system
    return system

def generate_system_with_bases(bases, other_numbers):
    """
    Generates integral system with fixed bases.
    bases: list of 1-3 fixed numbers.
    other_numbers: list of numbers to rotate.
    """
    k_bases = len(bases)
    k_needed = 5 - k_bases
    
    if k_needed <= 0: return []
    if len(other_numbers) < k_needed: return []
    
    # Generate combinations of the 'other' numbers
    combos_others = itertools.combinations(other_numbers, k_needed)
    
    final_system = []
    for comp in combos_others:
        # Merge base + completion
        col = sorted(list(bases) + list(comp))
        final_system.append(tuple(col))
        
    return final_system

def generate_crossword_system(numbers):
    """
    Generates a 5x5 Crossword system (Cruciverba).
    Requires exactly 25 numbers.
    Returns 12 columns: 5 rows + 5 cols + 2 diagonals.
    """
    if len(numbers) != 25:
        return []
        
    # Sort just in case, or keep order? Usually keeping order is better for randomization
    # But for a system, let's treat input as the grid order (user responsibility or random shuffle)
    grid = [numbers[i:i+5] for i in range(0, 25, 5)]
    
    columns = []
    
    # 1. Rows
    for row in grid:
        columns.append(tuple(sorted(row)))
        
    # 2. Cols
    for c in range(5):
        col = [grid[r][c] for r in range(5)]
        columns.append(tuple(sorted(col)))
        
    # 3. Diagonals
    diag1 = [grid[i][i] for i in range(5)]
    diag2 = [grid[i][4-i] for i in range(5)]
    
    columns.append(tuple(sorted(diag1)))
    columns.append(tuple(sorted(diag2)))
    
    return columns
