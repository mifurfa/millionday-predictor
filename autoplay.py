import pandas as pd
import analyzer
import backtester

def run_strategy_tournament(data, days_to_test=30):
    """
    Simulates multiple strategies over the last 'days_to_test' draws.
    Returns: DataFrame with cumulative results for each strategy.
    """
    
    strategies = {
        "Classic (Bilanciato)": "classic",
        "Smart Filters (Sperimentale)": "smart",
        # "Spy Master (Spie)": "spy" # To be implemented in analyzer if not implicitly handled
    }
    
    # Initialize Scoreboard
    results = {name: {"Spesa": 0, "Vincita": 0, "Profitto": 0, "Vittorie": 0} for name in strategies}
    
    # Slice data for testing
    if len(data) <= days_to_test:
        test_data = data
    else:
        test_data = data[-days_to_test:]
        
    print(f"Starting Tournament on {len(test_data)} days...")
    
    # Iterate through days in the test period
    for i in range(len(test_data)):
        # Define the "current" day we are simulating
        current_draw = test_data[i]
        
        # Historical data available up to THIS point (excluding current draw)
        # We need to find the index of current_draw in the FULL data list
        # data index is continuous.
        # Let's rely on data being sorted.
        # history = data[: -(days_to_test - i)] # This slicing is tricky if not perfectly aligned
        
        # Better: find index in full data
        try:
            full_idx = data.index(current_draw)
        except ValueError:
            continue
            
        history = data[:full_idx]
        
        if len(history) < 50: continue # Need minimum history
        
        # Pre-calculate stats for this point in time
        freq, delays, hot_freq = analyzer.calculate_stats(history)
        spy_map = analyzer.analyze_spy_numbers(history)
        last_draw_nums = history[-1]['numbers']
        
        # winning numbers for verification
        winning_numbers = set(current_draw['numbers'])
        extra_numbers = set(current_draw['extra']) if current_draw.get('extra') else set()
        
        # Run each strategy
        for strat_name, method_code in strategies.items():
            # Generate Prediction
            preds = analyzer.generate_predictions(
                freq, delays, hot_freq, 
                spy_map=spy_map, 
                last_draw_numbers=last_draw_nums, 
                method=method_code
            )
            
            # Extract the 3 columns
            played_columns = [
                preds['Colonna 1 (Top Score)'],
                preds['Colonna 2 (High Score)'],
                preds['Colonna 3 (Medium Score)']
            ]
            
            # Calculate Costs (6 Euro fixed)
            daily_cost = 6
            results[strat_name]["Spesa"] += daily_cost
            
            # Check Winnings
            daily_win = 0
            
            for col in played_columns:
                col_set = set(col)
                matches = len(col_set.intersection(winning_numbers))
                
                # Base Prize
                base_prize = backtester.PRIZES.get(matches, 0)
                
                # Extra Prize
                matches_extra = len(col_set.intersection(extra_numbers))
                extra_prize = backtester.PRIZES_EXTRA.get(matches_extra, 0)
                
                daily_win += base_prize + extra_prize
            
            results[strat_name]["Vincita"] += daily_win
            results[strat_name]["Profitto"] += (daily_win - daily_cost)
            
            if daily_win > 0:
                results[strat_name]["Vittorie"] += 1
                
    # Convert to DataFrame
    df_rows = []
    for name, stats in results.items():
        row = stats.copy()
        row["Strategia"] = name
        row["ROI %"] = round((row["Profitto"] / row["Spesa"] * 100), 2) if row["Spesa"] > 0 else 0
        df_rows.append(row)
        
    df = pd.DataFrame(df_rows)
    # Reorder cols
    df = df[["Strategia", "Spesa", "Vincita", "Profitto", "ROI %", "Vittorie"]]
    df = df.sort_values(by="Profitto", ascending=False)
    
    return df
