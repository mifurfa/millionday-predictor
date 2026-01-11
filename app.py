import streamlit as st
import pandas as pd
import fetcher
import analyzer
import json
import time
import backtester
import systems
import systems
import pdf_exporter
import autoplay

st.set_page_config(
    page_title="Million Day AI Predictor",
    page_icon="🔮",
    layout="wide"
)

# PWA Integration
try:
    import pwa_helper
    pwa_helper.inject_pwa()
except Exception as e:
    pass  # PWA is optional, don't break the app if it fails

# Custom CSS for aesthetics
st.markdown("""
    <style>
    /* Mobile Optimization: Reduce padding */
    .block-container {
        padding-top: 2rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }
    
    .big-font {
        font-size:30px !important;
        font-weight: bold;
        color: #4CAF50;
    }
    .stButton>button {
        width: 100%;
        background-color: #ff4b4b;
        color: white;
        border-radius: 8px;
    }
    
    /* Winning Balls Style */
    .ball-container {
        display: flex;
        justify-content: flex-start; /* Left align on mobile usually better, or center */
        gap: 8px;
        flex-wrap: wrap;
        margin-top: 10px;
        margin-bottom: 10px;
    }
    
    @media (min-width: 600px) {
        .ball-container {
            justify-content: center; /* Center on Desktop */
        }
    }
    
    .ball {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: 18px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.3);
        border: 2px solid white;
    }
    
    .ball-red {
        background: linear-gradient(145deg, #ff4b4b, #d41b1b);
    }
    
    .ball-blue {
        background: linear-gradient(145deg, #2196F3, #1976D2);
    }
    
    .ball-green {
        background: linear-gradient(145deg, #4CAF50, #2E7D32);
    }
    
    .stat-card {
        background-color: #262730;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #414141;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🔮 Million Day AI Predictor")
st.caption("Analisi statistica avanzata e previsioni automatiche")

# Sidebar
with st.sidebar:
    st.header("Gestione Dati")
    if st.button("🔄 Aggiorna Estrazioni"):
        with st.spinner("Scaricamento nuovi dati da Lottologia..."):
            count = fetcher.fetch_and_update()
            if count > 0:
                st.success(f"Scaricati {count} nuovi concorsi!")
                time.sleep(1) # Visual pause
                st.rerun()
            else:
                st.info("Archivio già aggiornato.")
    
    st.markdown("---")
    st.markdown("**Impostazioni Algoritmo**")
    algo_choice = st.radio(
        "Metodo di Calcolo:",
        ["Classico (Bilanciato)", "Smart Filters (Sperimentale)"],
        index=0,
        help="Classico: Usa i numeri con punteggio puro.\nSmart: Applica filtri somma e pari/dispari (più restrittivo)."
    )
    
    selected_method = "classic" if "Classico" in algo_choice else "smart"

    st.info("""
    L'IA analizza lo storico completo (2018-Oggi) calcolando:
    - 📉 Ritardi
    - 📈 Frequenze (Trend)
    - ⚖️ Bilanciamento
    
    Genera 3 colonne ottimizzate per coprire i 15 numeri più probabili.
    """)
    
    with st.expander("🏆 Tabella Premi e Vincite"):
        st.markdown("""
        **Million Day (1€)**
        *   **5 Punti**: 1.000.000€
        *   **4 Punti**: 1.000€
        *   **3 Punti**: 50€
        *   **2 Punti**: 2€
        
        **Extra (1€ Aggiuntivo)**
        *   **5 Punti**: 100.000€
        *   **4 Punti**: 1.000€
        *   **3 Punti**: 100€
        *   **2 Punti**: 4€
        
        *Le vincite si sommano se indovini numeri in entrambe le estrazioni.*
        """)

# Load Data
try:
    data = analyzer.load_data()
    last_draw = data[-1]
    
    # Calculate Stats
    freq, delays, hot_freq = analyzer.calculate_stats(data)
    spy_map = analyzer.analyze_spy_numbers(data)
    preds = analyzer.generate_predictions(freq, delays, hot_freq, spy_map=spy_map, last_draw_numbers=last_draw['numbers'], method=selected_method)
    
    # --- Main Layout ---
    
    # 1. Last Draw Section
    st.subheader("🏁 Ultima Estrazione")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(f"**Data:** {last_draw['date']} | **Ore:** {last_draw['time']}")
        
        # Display numbers as CSS balls (Responsive)
        balls_html = '<div class="ball-container">'
        for n in last_draw['numbers']:
            balls_html += f'<div class="ball ball-red">{n}</div>'
        balls_html += '</div>'
        
        st.markdown(balls_html, unsafe_allow_html=True)
            
        if last_draw.get('extra'):
            st.caption("Numeri Extra")
            extra_html = '<div class="ball-container">'
            for n in last_draw['extra']:
                extra_html += f'<div class="ball ball-green">{n}</div>'
            extra_html += '</div>'
            st.markdown(extra_html, unsafe_allow_html=True)

    st.markdown("---")

    # 2. Predictions Section (The 3 Columns)
    st.header("🧠 Le 3 Colonne Consigliate")
    st.markdown("Basate sui **Top 15** numeri per punteggio statistico.")

    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.markdown("### 🥇 I Top 5")
        st.caption("I numeri statisticamente più forti.")
        
        html = '<div class="ball-container">'
        for n in preds['Colonna 1 (Top Score)']:
            # Tooltip via title attribute
            html += f'<div class="ball ball-blue" title="Ritardo: {delays[n]}">{n}</div>'
        html += '</div>'
        st.markdown(html, unsafe_allow_html=True)
            
    with c2:
        st.markdown("### 🥈 Le Alternative")
        st.caption("Alta probabilità, subito dopo i primi 5.")
        
        html = '<div class="ball-container">'
        for n in preds['Colonna 2 (High Score)']:
            html += f'<div class="ball ball-blue" title="Ritardo: {delays[n]}">{n}</div>'
        html += '</div>'
        st.markdown(html, unsafe_allow_html=True)

    with c3:
        st.markdown("### 🥉 Copertura")
        st.caption("Numeri 'caldi' o buoni ritardatari per coprire.")
        
        html = '<div class="ball-container">'
        for n in preds['Colonna 3 (Medium Score)']:
            html += f'<div class="ball ball-blue" title="Ritardo: {delays[n]}">{n}</div>'
        html += '</div>'
        st.markdown(html, unsafe_allow_html=True)
            
    st.divider()
    
    st.divider()
    
    # PDF Export for Main Predictions
    # Generate bytes on the fly (it's fast enough)
    cols_to_print = [
         preds['Colonna 1 (Top Score)'],
         preds['Colonna 2 (High Score)'],
         preds['Colonna 3 (Medium Score)']
    ]
    pdf_bytes = pdf_exporter.export_to_pdf(cols_to_print, title="Previsioni 3 Colonne AI")
    
    if pdf_bytes:
        st.download_button(
            label="📄 Scarica PDF Previsioni 3 Colonne",
            data=pdf_bytes,
            file_name="millionday_previsioni.pdf",
            mime="application/pdf"
        )
    
    # 3. Stats & History Section
    
    # 3. Stats & History Section
    st.subheader("📊 Analisi e Archivio")
    
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["🔥 Trend", "🐢 Ritardatari", "📂 Archivio", "🧪 Simulatore", "🧮 Sistemi", "🤖 Auto-Play"])
    
    # ... (Tabs 1-4 same as before)
    
        
    with tab1:
        st.markdown("### 🔥 Numeri Frequenti")
        # Top 10 Frequenti
        top_freq = hot_freq.most_common(10)
        df_freq = pd.DataFrame(top_freq, columns=["Numero", "Uscite (ultime 50)"])
        st.bar_chart(df_freq.set_index("Numero"), color="#FF4B4B")
        
        st.divider()
        st.markdown("### 🕵️ Numeri Spia (Novità)")
        st.caption("Analisi basata sull'ultima estrazione. Se ieri sono usciti X, Y, Z... cosa esce di solito dopo?")
        
        # Get last draw numbers
        last_nums = last_draw['numbers']
        st.write(f"Ultima estrazione: **{last_nums}**")
        
        spy_data = []
        for n in last_nums:
            if n in spy_map:
                followers = spy_map[n].most_common(3)
                followers_str = ", ".join([f"{num} ({cnt})" for num, cnt in followers])
                spy_data.append({"Numero Uscito": n, "Chiama Spesso": followers_str})
                
        st.table(pd.DataFrame(spy_data))

        
    with tab2:
        # Top 10 Ritardatari
        sorted_delays = sorted(delays.items(), key=lambda x: x[1], reverse=True)[:10]
        df_delay = pd.DataFrame(sorted_delays, columns=["Numero", "Giorni di Assenza"])
        st.bar_chart(df_delay.set_index("Numero"), color="#4CAF50")

    with tab3:
        st.header("🔎 Ricerca Combinazioni")
        st.markdown("Seleziona uno o più numeri per vedere se sono mai usciti insieme e quando.")
        
        search_nums = st.multiselect("Numeri da cercare:", options=list(range(1, 56)))
        
        # Prepare DataFrame for usage
        # We build it once, then filter
        display_data = []
        for d in reversed(data): # Show newest first
            row = {
                "Data": d['date'],
                "Ora": d['time'],
                "Numeri": d['numbers'], # Keep as list for filtering
                "Extra": d.get('extra', [])
            }
            display_data.append(row)
            
        df_history = pd.DataFrame(display_data)
        
        if search_nums:
            # Filter logic: Check if search_nums is subset of row['Numeri']
            search_set = set(search_nums)
            
            def has_combo(row_nums):
                return search_set.issubset(set(row_nums))
                
            filtered_df = df_history[df_history['Numeri'].apply(has_combo)].copy()
            
            count = len(filtered_df)
            if count > 0:
                st.success(f"La combinazione esatta **{search_nums}** è uscita **{count}** volte!")
            else:
                st.warning(f"La combinazione esatta **{search_nums}** non è mai uscita nella storia del Million Day.")
            
            # --- Win Stats Logic ---
            if len(search_nums) >= 2:
                st.divider()
                st.markdown("### 📊 Statistiche Vincite con questi numeri")
                st.caption(f"Simulazione giocando 1€ Base + 1€ Extra (Totale 2€) su ogni estrazione.")
                
                wins_base = {2: 0, 3: 0, 4: 0, 5: 0}
                wins_extra = {2: 0, 3: 0, 4: 0, 5: 0}
                
                total_winnings = 0
                
                # Iterate all history to count partial matches
                for d in data:
                    drawn_set = set(d['numbers'])
                    search_set_full = set(search_nums)
                    
                    # 1. Base Game
                    matches = len(search_set_full.intersection(drawn_set))
                    if matches >= 2:
                        wins_base[matches] += 1
                        total_winnings += backtester.PRIZES.get(matches, 0)
                        
                    # 2. Extra Game
                    if d.get('extra'):
                        extra_set = set(d['extra'])
                        matches_extra = len(search_set_full.intersection(extra_set))
                        if matches_extra >= 2:
                            wins_extra[matches_extra] += 1
                            total_winnings += backtester.PRIZES_EXTRA.get(matches_extra, 0)
                        
                c1, c2, c3, c4 = st.columns(4)
                
                def format_stat(count, win_amount):
                    return f"{count} ({count * win_amount}€)"

                c1.metric("Ambi (2)", f"{wins_base[2] + wins_extra[2]}", help=f"Base: {wins_base[2]} | Extra: {wins_extra[2]}")
                c2.metric("Terne (3)", f"{wins_base[3] + wins_extra[3]}", help=f"Base: {wins_base[3]} | Extra: {wins_extra[3]}")
                c3.metric("Quaterne (4)", f"{wins_base[4] + wins_extra[4]}", help=f"Base: {wins_base[4]} | Extra: {wins_extra[4]}")
                c4.metric("Cinquine (5)", f"{wins_base[5] + wins_extra[5]}", help=f"Base: {wins_base[5]} | Extra: {wins_extra[5]}")
                
                st.metric("💰 Vincita Totale Teorica", f"{total_winnings}€")
                
                if wins_base[5] > 0 or wins_extra[5] > 0:
                    st.balloons()
            # -----------------------

            # Formatting for display
            filtered_df['Numeri'] = filtered_df['Numeri'].apply(lambda x: " - ".join(map(str, x)))
            filtered_df['Extra'] = filtered_df['Extra'].apply(lambda x: " - ".join(map(str, x)) if x else "")
            
            st.dataframe(
                filtered_df,
                use_container_width=True,
                column_config={
                    "Data": st.column_config.TextColumn("Data", width="medium"),
                    "Ora": st.column_config.TextColumn("Ora", width="small"),
                    "Numeri": st.column_config.TextColumn("Numeri Vincenti", width="large"),
                    "Extra": st.column_config.TextColumn("Numeri Extra", width="large"),
                },
                hide_index=True
            )
            
        else:
            # Show All
            st.markdown("### 📜 Tutto l'Archivio")
            # Format lists to strings for display
            df_display = df_history.copy()
            df_display['Numeri'] = df_display['Numeri'].apply(lambda x: " - ".join(map(str, x)))
            df_display['Extra'] = df_display['Extra'].apply(lambda x: " - ".join(map(str, x)) if x else "")

            st.dataframe(
                df_display, 
                use_container_width=True,
                column_config={
                    "Data": st.column_config.TextColumn("Data", width="medium"),
                    "Ora": st.column_config.TextColumn("Ora", width="small"),
                    "Numeri": st.column_config.TextColumn("Numeri Vincenti", width="large"),
                    "Extra": st.column_config.TextColumn("Numeri Extra", width="large"),
                },
                hide_index=True
            )

    with tab4:
        st.markdown("### 🧪 Verifica il Metodo")
        st.caption("Il simulatore torna indietro nel tempo e verifica cosa sarebbe successo giocando le previsioni dell'IA.")
        
        days_to_test = st.slider("Numero di estrazioni passate da testare", min_value=10, max_value=100, value=30)
        
        if st.button("🚀 Avvia Simulazione"):
            with st.spinner(f"Simulazione di {days_to_test} giocate ({selected_method})..."):
                results_df = backtester.run_backtest(data, days_to_test, method=selected_method)
                
                # Financial Metrics
                total_spent = len(results_df) * 6 # 6 euro per day
                total_won = results_df['Profitto'].sum() + total_spent # Profit = Win - Cost, so Win = Profit + Cost
                net_profit = results_df['Profitto'].sum()
                
                m1, m2, m3 = st.columns(3)
                m1.metric("Spesa Totale", f"{total_spent}€")
                m2.metric("Vincita Totale", f"{total_won}€")
                m3.metric("Profitto Netto", f"{net_profit}€", delta=f"{net_profit}€")
                
                st.markdown("### 📉 Andamento Bilancio")
                st.line_chart(results_df.set_index("Data")['Bilancio'])
                
                st.markdown("### Dettaglio Giocate")
                
                def highlight_wins(val):
                    color = ''
                    if val == 'Ambo': color = 'background-color: #90ee90; color: black'
                    elif val == 'Terno': color = 'background-color: #32cd32; color: black'
                    elif val == 'Quaterna': color = 'background-color: #008000; color: white'
                    elif val == 'CINQUINA!': color = 'background-color: #ffd700; color: black'
                    return color

                st.dataframe(
                    results_df.style.map(highlight_wins, subset=['Miglior Risultato']),
                    use_container_width=True
                )
                
    with tab5:
        st.header("🧮 Generatore di Sistemi Integrali")
        st.markdown("Seleziona più di 5 numeri. Il sistema genererà tutte le combinazioni possibili (Cinquine) per garantirti la vincita matematica se i numeri estratti sono nel tuo gruppo.")
        
        # Custom styles to make radio horizontal and cleaner
        st.write("### 1. Scegli la Tipologia")
        sys_type = st.radio(
            "Tipo di Sistema:", 
            ["Integrale", "Ridotto (Ortogonale)", "Con Basi (Fisse)", "Cruciverba (5x5)"], 
            index=0,
            horizontal=True,
            label_visibility="collapsed"
        )
        
        st.write("### 2. Seleziona i Numeri")
        
        # Suggest Top Numbers
        if 'sys_selected_nums' not in st.session_state:
             st.session_state.sys_selected_nums = []

        top_suggested = preds['Ritardatari'] + preds['Frequenti']
        top_suggested = list(dict.fromkeys(top_suggested))[:10] # remove dupes
        
        if not st.session_state.sys_selected_nums:
             st.session_state.sys_selected_nums = top_suggested[:7]

        # AI Button (Dynamic based on system type)
        target_count = 25 if sys_type == "Cruciverba (5x5)" else 10
        btn_label = f"🤖 Popola con i Migliori {target_count} Numeri (IA)"
        
        if st.button(btn_label):
             scores = preds.get('Scores', {})
             sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
             best_n = [n for n, s in sorted_scores[:target_count]]
             st.session_state.sys_selected_nums = best_n
             st.session_state["multiselect_systems"] = best_n # Force update widget state
             st.rerun()

        selected_numbers = st.multiselect(
            "Numeri scelti:",
            options=list(range(1, 56)),
            default=st.session_state.sys_selected_nums,
            key="multiselect_systems" 
        )
        st.session_state.sys_selected_nums = selected_numbers
        
        st.divider()
        st.write(f"### 3. Sviluppo Sistema ({sys_type})")

        combos = []
        
        # Validation Logic based on Type
        if sys_type == "Cruciverba (5x5)":
            if len(selected_numbers) != 25:
                st.warning(f"⚠️ Per il Cruciverba servono ESATTAMENTE 25 numeri. (Ne hai selezionati {len(selected_numbers)})")
            else:
                combos = systems.generate_crossword_system(selected_numbers)
                st.caption("Genera 12 Colonne: 5 Righe + 5 Colonne + 2 Diagonali.")
                
        elif sys_type == "Con Basi (Fisse)":
            if len(selected_numbers) < 5:
                st.warning("⚠️ Seleziona almeno 5 numeri in totale.")
            else:
                st.markdown("Seleziona quali numeri (tra quelli scelti sopra) vuoi usare come **FISSI**.")
                bases = st.multiselect("Basi (1 o 2 numeri)", options=selected_numbers, max_selections=2)
                
                if not bases:
                    st.warning("Seleziona almeno 1 base.")
                else:
                    others = [n for n in selected_numbers if n not in bases]
                    if len(others) < (5 - len(bases)):
                         st.error("Numeri insufficienti per completare le colonne.")
                    else:
                         combos = systems.generate_system_with_bases(bases, others)
                         st.caption(f"Le colonne conterranno SEMPRE {bases} + gireranno gli altri.")
                         
        elif len(selected_numbers) < 5:
             st.warning("⚠️ Seleziona almeno 5 numeri per generare un sistema.")
            
        else:
            # Integrale or Ridotto logic for valid inputs
            if sys_type == "Integrale":
                combos = systems.generate_integral_system(selected_numbers)
                st.caption(f"Garanzia: 5 punti (se estratti 5).")
            
            elif sys_type == "Ridotto (Ortogonale)":
                g_level = st.selectbox("Livello di Garanzia", [2, 3, 4], index=1, format_func=lambda x: f"Garanzia {x} (es. Terno)" if x==3 else f"Garanzia {x}")
                with st.spinner("Elaborazione sistema ridotto..."):
                    combos = systems.generate_reduced_system(selected_numbers, guarantee=g_level)
                st.caption(f"Garanzia: {g_level} punti assicurati (se i 5 estratti sono tra i tuoi numeri).")


        if combos:
            num_cols = len(combos)
            cost_base = num_cols * 1
            cost_extra = num_cols * 2 # 1+1
            
            st.success(f"Sistema generato: {num_cols} colonne.")
            
            c1, c2 = st.columns(2)
            c1.metric("Costo (Solo Base)", f"{cost_base}€")
            c2.metric("Costo (Base + Extra)", f"{cost_extra}€")
            
            # PDF Export for System
            sys_bytes = pdf_exporter.export_to_pdf(combos, title=f"Sistema {sys_type} - {len(selected_numbers)} Numeri")
            if sys_bytes:
                 st.download_button("📄 Scarica Schedina Sistema (PDF)", sys_bytes, "sistema_millionday.pdf", "application/pdf")
            
            if st.checkbox("Mostra Colonne Generate", value=True):
                # Display nicely
                df_sys = pd.DataFrame(combos, columns=["N1", "N2", "N3", "N4", "N5"])
                df_sys.index += 1 # 1-based index
                st.dataframe(df_sys, use_container_width=True)
                
            # --- System Backtest ---
            st.divider()
            st.subheader("🧪 Test Storico del Sistema")
            st.caption("Verifica cosa sarebbe successo se avessi giocato QUESTE colonne nelle estrazioni passate.")
            
            bt_cols = st.columns([1, 1, 1])
            with bt_cols[0]:
                past_draws = st.number_input("Estrazioni da testare:", min_value=5, max_value=100, value=20, step=5)
            with bt_cols[1]:
                st.write("") # Spacer
                include_extra = st.checkbox("Gioca anche Extra (+1€)", value=True)
            with bt_cols[2]:
                st.write("") # Spacer
                if st.button("⏪ Simula nel Passato"):
                     summary, df_bt = backtester.backtest_static_system(data, combos, num_draws=past_draws, include_extra=include_extra)
                     
                     if summary:
                         b1, b2, b3 = st.columns(3)
                         b1.metric("Costo Totale", f"{summary['cost']}€")
                         b2.metric("Vincita Totale", f"{summary['win']}€")
                         b3.metric("Bilancio", f"{summary['profit']}€", delta=f"{summary['profit']}€")
                         
                         st.dataframe(df_bt, use_container_width=True)
                     else:
                         st.error("Dati insufficienti per il test.")
            # -----------------------


        st.divider()
        st.subheader("🎂 Sistema Date di Nascita")
        st.markdown("Inserisci fino a 4 date. Il sistema estrarrà i numeri, li normalizzerà (1-55) e creerà **4 Colonne** ottimizzate.")
        
        c_dates = st.container()
        dates_input = []
        
        cols_input = st.columns(4)
        for i in range(4):
            with cols_input[i]:
                st.markdown(f"**Persona {i+1}**")
                d = st.number_input(f"Giorno {i+1}", 0, 31, 0, key=f"d{i}")
                m = st.number_input(f"Mese {i+1}", 0, 12, 0, key=f"m{i}")
                y = st.number_input(f"Anno {i+1}", 0, 2026, 0, key=f"y{i}")
                if d > 0 and m > 0 and y > 0:
                    dates_input.append((d, m, y))
        
        if st.button("🎁 Sviluppa Colonne Date & IA"):
            if not dates_input:
                st.warning("Inserisci almeno una data completa.")
            else:
                # Use predictions as filler and scoring
                scores = preds.get('Scores', {})
                date_cols = systems.generate_birth_date_system(dates_input, scores=scores)
                
                st.success(f"Analizzati numeri e generate {len(date_cols)} colonne ottimizzate!")
                st.caption("Il sistema ha mescolato le tue date con le proiezioni statistiche dell'IA per massimizzare la probabilità.")
                
                # Create a nice layout for the 4 columns
                dcols = st.columns(4)
                for idx, col in enumerate(date_cols):
                    with dcols[idx]:
                        st.info(f"**Colonna {idx+1}**")
                        html = '<div class="ball-container" style="justify-content: center; gap: 4px;">'
                        for n in col:
                            html += f'<div class="ball ball-blue" style="width:30px; height:30px; font-size:14px;">{n}</div>'
                        html += '</div>'
                        st.markdown(html, unsafe_allow_html=True)

                # Export PDF Button
                st.divider()
                pdf_bytes_sys = pdf_exporter.export_to_pdf(date_cols, title="Sistemi Date di Nascita")
                if pdf_bytes_sys:
                    st.download_button(
                        label="📄 Scarica PDF Schedine",
                        data=pdf_bytes_sys,
                        file_name="millionday_date_system.pdf",
                        mime="application/pdf"
                    )

    with tab6:
        st.header("🤖 Torneo Strategie (Auto-Play)")
        st.markdown("""
        L'IA mette a confronto diverse strategie simulando le estrazioni degli ultimi 2 mesi.
        Quale algoritmo avrebbe guadagnato di più?
        """)
        
        sim_days = st.slider("Giorni da simulare", 10, 90, 45, key="autoplay_slider")
        
        if st.button("🏁 Avvia Torneo Strategie"):
            with st.spinner(f"Simulazione di {sim_days} giorni per tutte le strategie in corso..."):
                leaderboard = autoplay.run_strategy_tournament(data, sim_days)
                
                st.success("Torneo completato! Ecco la classifica:")
                
                # Highlight best
                best_strat = leaderboard.iloc[0]
                profit = best_strat['Profitto']
                if profit > 0:
                    st.balloons()
                    st.success(f"🏆 Vincitore: **{best_strat['Strategia']}** con un profitto di **{profit}€**")
                else:
                    st.warning(f"🏆 Vincitore (o miglior perdente): **{best_strat['Strategia']}** ({profit}€)")
                
                st.dataframe(
                    leaderboard.style.format({
                        "Spesa": "{:.0f}€",
                        "Vincita": "{:.0f}€",
                        "Profitto": "{:.0f}€",
                        "ROI %": "{:.2f}%"
                    }),
                    use_container_width=True
                )
                
                st.markdown("### 💡 Consiglio dell'IA")
                if best_strat['Strategia'] == "Classic (Bilanciato)":
                    st.info("Il metodo **Classico** sembra il più solido ultimamente. Continua a usarlo.")
                elif best_strat['Strategia'] == "Smart Filters (Sperimentale)":
                    st.info("I **Filtri Smart** stanno funzionando alla grande! Forse vale la pena rischiare con questo metodo.")
                else:
                    st.info(f"La strategia **{best_strat['Strategia']}** sta sovraperformando le altre.")



except Exception as e:
    st.error(f"Errore nel caricamento dati: {e}")
    st.warning("Assicurati di aver estratto i dati o clicca su 'Aggiorna Estrazioni'")

