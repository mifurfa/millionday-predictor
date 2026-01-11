import analyzer
import pandas as pd

# Prize Structures
PRIZES = {
    2: 2,
    3: 50,
    4: 1000,
    5: 1000000
}

PRIZES_EXTRA = {
    2: 4,
    3: 100,
    4: 1000,
    5: 100000
}

def check_win(prediction, actual_numbers):
    # Intersection of sets
    hits = set(prediction).intersection(set(actual_numbers))
    return len(hits), list(hits)

def calculate_payout(hits, is_extra=False):
    # Million Day Payouts
    if not is_extra:
        return PRIZES.get(hits, 0)
    else:
        return PRIZES_EXTRA.get(hits, 0)


def run_backtest(data, num_draws=30, method="classic"):
    """
    Simulates playing the algorithm for the last 'num_draws' extractions.
    Cost: 1E Base + 1E Extra per column. Total 2E per column.
    """
    results = []
    
    # We need enough data to make a prediction BEFORE the test period.
    # Ensure available data > num_draws
    if len(data) <= num_draws + 50:
         return pd.DataFrame([{"Error": "Not enough historical data for this range"}])
         
    # The range to test: from (End - num_draws) to End
    test_range_start_index = len(data) - num_draws
    
    cumulative_balance = 0
    
    for i in range(test_range_start_index, len(data)):
        target_draw = data[i]
        
        # Historical Data: All draws BEFORE target_draw
        history_slice = data[:i]
        
        # Generate prediction based on history slice
        freq, delays, hot_freq = analyzer.calculate_stats(history_slice)
        preds = analyzer.generate_predictions(freq, delays, hot_freq, method=method)
        
        # Actual numbers
        actual = target_draw['numbers']
        actual_extra = target_draw.get('extra', [])
        
        # Daily Cost: 3 Columns * (1 Base + 1 Extra) = 6 Euro
        daily_cost = 6
        daily_win = 0
        
        cols = [preds['Colonna 1 (Top Score)'], preds['Colonna 2 (High Score)'], preds['Colonna 3 (Medium Score)']]
        
        best_outcome = "Perso"
        max_hits_base = 0
        
        for col in cols:
            # Check Base
            hits, _ = check_win(col, actual)
            daily_win += calculate_payout(hits, is_extra=False)
            if hits > max_hits_base: max_hits_base = hits
            
            # Check Extra (only if Extra numbers exist in draw)
            if actual_extra:
                hits_extra, _ = check_win(col, actual_extra)
                daily_win += calculate_payout(hits_extra, is_extra=True)
            
        cumulative_balance += (daily_win - daily_cost)
        
        if max_hits_base == 2: best_outcome = "Ambo"
        elif max_hits_base == 3: best_outcome = "Terno"
        elif max_hits_base == 4: best_outcome = "Quaterna"
        elif max_hits_base == 5: best_outcome = "CINQUINA!"
        
        results.append({
            "Data": target_draw['date'],
            "Numeri": str(actual),
            "Extra": str(actual_extra),
            "Spesa": f"-{daily_cost}€",
            "Vincita": f"{daily_win}€",
            "Profitto": daily_win - daily_cost,
            "Bilancio": cumulative_balance,
            "Miglior Risultato": best_outcome
        })
        
    return pd.DataFrame(results)
    return pd.DataFrame(results)

def backtest_static_system(data, system_columns, num_draws=20, include_extra=True):
    """
    Tests a FIXED set of columns against the last 'num_draws' extractions.
    Returns summary metrics and a detailed DataFrame.
    """
    if len(data) < num_draws:
        return None, pd.DataFrame()
        
    # Slice the data: Last N draws
    test_data = data[-num_draws:]
    
    results = []
    total_cost = 0
    total_win = 0
    
    # Cost per draw: 2E if extra, 1E if not
    cost_per_col = 2 if include_extra else 1
    cost_per_draw = len(system_columns) * cost_per_col
    
    for draw in test_data:
        daily_win = 0
        actual = draw['numbers']
        actual_extra = draw.get('extra', [])
        
        # Check all columns in the system
        best_hit = 0
        
        for col in system_columns:
            # Base
            hits, _ = check_win(col, actual)
            daily_win += calculate_payout(hits, is_extra=False)
            if hits > best_hit: best_hit = hits
            
            # Extra
            if include_extra and actual_extra:
                hits_extra, _ = check_win(col, actual_extra)
                daily_win += calculate_payout(hits_extra, is_extra=True)
        
        total_cost += cost_per_draw
        total_win += daily_win
        
        outcome_label = "Perso"
        if best_hit == 2: outcome_label = "Ambo"
        elif best_hit == 3: outcome_label = "Terno"
        elif best_hit == 4: outcome_label = "Quaterna"
        elif best_hit == 5: outcome_label = "CINQUINA!"
        
        results.append({
            "Data": draw['date'],
            "Numeri Estratti": str(actual),
            "Vincita": f"{daily_win}€",
            "Miglior Punto": outcome_label,
            "Profitto": daily_win - cost_per_draw
        })
        
    return {
        "cost": total_cost,
        "win": total_win,
        "profit": total_win - total_cost
    }, pd.DataFrame(results)
