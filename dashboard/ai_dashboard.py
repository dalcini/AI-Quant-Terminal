import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Macro Financial Dashboard", layout="wide")

# --- SIDEBAR NAVIGATION ---
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to:", ["Executive Summary", "AI Stock Analysis", "Sector Comparison", "Tech Eras",  "Options Pricer"])

# --- DATABASE CONNECTION ---
def get_data(query):
    conn = mysql.connector.connect(
        host="localhost",
        user="pattycakes",
        password="pattycakes123", # YOUR PASSWORD
        database="finance_project"
    )
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# ==========================================
# PAGE 1: EXECUTIVE SUMMARY
# ==========================================
if page == "Executive Summary":
    st.title("📈 The AI Paradigm Shift: A 5-Year Macro Analysis")
    st.markdown("""
    **Welcome.** This dashboard tells the story of how the global stock market shifted its focus from traditional sectors and cloud software to Artificial Intelligence between 2019 and 2024. 
    Use the sidebar to dive deep into the risk profiles, sector rotations, and historical tech eras.
    """)
    
    st.divider()
    
    # --- KPI METRICS ---
    st.subheader("The Headline Numbers")
    
    try:
        # Load data to calculate metrics
        df_sectors = get_data("SELECT * FROM sector_comparison ORDER BY trade_date")
        df_ai = get_data("SELECT * FROM tech_eras_comparison WHERE asset = 'AI Boom (2020s)' ORDER BY trade_date")
        
        # Calculate final wealth
        final_ai = df_ai['cumulative_wealth'].iloc[-1]
        final_spy = df_sectors[df_sectors['ticker'] == 'QQQ']['cumulative_wealth'].iloc[-1]
        final_oil = df_sectors[df_sectors['ticker'] == 'XLE']['cumulative_wealth'].iloc[-1]
        
        col1, col2, col3 = st.columns(3)
        col1.metric("$10k in Nvidia (AI)", f"${final_ai:,.0f}", "Massive Outperformance")
        col2.metric("$10k in Nasdaq (Tech)", f"${final_spy:,.0f}", "Strong Growth")
        col3.metric("$10k in Oil & Gas", f"${final_oil:,.0f}", "Stagnant")
    except Exception as e:
        st.warning("Please run the pipeline scripts to populate the database.")

    st.divider()
    
    # --- THE WINNER CHART ---
    st.subheader("🏆 5-Year Total Return by Sector")
    st.markdown("If you had invested $10,000 in 2019, which sector won?")
    
    try:
        latest_wealth = df_sectors.groupby('sector')['cumulative_wealth'].last().reset_index()
        latest_wealth['Total_Return_%'] = ((latest_wealth['cumulative_wealth'] - 10000) / 10000) * 100
        
        fig_bar = px.bar(
            latest_wealth.sort_values('Total_Return_%', ascending=False),
            x='Total_Return_%',
            y='sector',
            orientation='h',
            color='Total_Return_%',
            color_continuous_scale='Viridis',
            text_auto='.0f'
        )
        fig_bar.update_layout(yaxis_title="", xaxis_title="Total Return (%)", coloraxis_showscale=False)
        st.plotly_chart(fig_bar, use_container_width=True)
    except Exception:
        st.info("Sector data not found. Please run sector_comparison.py")

    st.divider()
    
    # --- THE MACRO NARRATIVE ---
    st.subheader("📖 The Story")
    st.markdown("""
    *   **2019 - 2021 (The Cloud Era):** Remote work drove massive growth in software and tech hardware. Nvidia began its rise, but was neck-and-neck with Microsoft and cloud ETFs.
    *   **2022 (The Rate Shock):** Inflation spiked, the Fed raised interest rates, and high-growth tech stocks crashed. Energy (Oil & Gas) was the only sector that survived.
    *   **2023 - 2024 (The AI Boom):** The release of ChatGPT triggered a frenzy. Nvidia's valuation exploded as it became the "picks and shovels" provider for the AI revolution. It left legacy sectors and even traditional software behind in the dust.
    """)

# ==========================================
# PAGE 2: AI STOCK ANALYSIS
# ==========================================
elif page == "AI Stock Analysis":
    st.title("🤖 AI Stock Deep Dive (2019-2024)")
    
    tickers = ["NVDA", "MSFT", "GOOGL", "AMD", "PLTR"]
    selected_tickers = st.sidebar.multiselect("Select AI Stocks:", tickers, default=["NVDA", "MSFT"])

    if selected_tickers:
        ticker_str = "', '".join(selected_tickers)
        
        df_prices = get_data(f"SELECT * FROM ai_stocks_daily WHERE ticker IN ('{ticker_str}') ORDER BY trade_date")
        df_prices['trade_date'] = pd.to_datetime(df_prices['trade_date'])
        
        df_metrics = get_data(f"SELECT * FROM ai_stock_metrics WHERE ticker IN ('{ticker_str}')")
        
        df_macro = get_data("SELECT * FROM macro_treasury_yield ORDER BY trade_date")
        df_macro['trade_date'] = pd.to_datetime(df_macro['trade_date'])

        # --- TODAY'S MOVERS SECTION ---
        st.subheader("📊 Today's Movers")
        
        unique_dates = sorted(df_prices['trade_date'].unique())
        if len(unique_dates) >= 2:
            latest_date = unique_dates[-1]
            previous_date = unique_dates[-2]
            
            cols = st.columns(len(selected_tickers))
            
            for i, ticker in enumerate(selected_tickers):
                latest_price = df_prices[(df_prices['ticker'] == ticker) & (df_prices['trade_date'] == latest_date)]['close_price'].values[0]
                prev_price = df_prices[(df_prices['ticker'] == ticker) & (df_prices['trade_date'] == previous_date)]['close_price'].values[0]
                
                pct_change = ((latest_price - prev_price) / prev_price) * 100
                
                cols[i].metric(
                    label=f"{ticker} (Latest)",
                    value=f"${latest_price:.2f}",
                    delta=f"{pct_change:.2f}%"
                )
        
        st.divider()

        st.subheader("📈 Stock Price vs. 10-Year Treasury Yield")
        fig1 = go.Figure()
        for ticker in selected_tickers:
            stock_data = df_prices[df_prices['ticker'] == ticker]
            fig1.add_trace(go.Scatter(x=stock_data['trade_date'], y=stock_data['close_price'], name=f"{ticker} Price", mode='lines'))
        
        fig1.add_trace(go.Scatter(x=df_macro['trade_date'], y=df_macro['treasury_yield'], name="10-Yr Treasury Yield (%)", mode='lines', yaxis='y2', line=dict(color='red', dash='dot')))
        
        fig1.update_layout(
            yaxis=dict(title="Stock Price (USD)", side="left"),
            yaxis2=dict(title="Treasury Yield (%)", side="right", overlaying="y"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            hovermode="x unified"
        )
        st.plotly_chart(fig1, use_container_width=True)

        st.subheader("⚖️ Risk vs. Reward")
        df_metrics = df_metrics.dropna()
        if not df_metrics.empty:
            fig2 = px.scatter(df_metrics, x='volatility_pct', y='total_return_pct', text='ticker', size='total_return_pct', color='ticker', size_max=40)
            fig2.update_traces(textposition='top center')
            st.plotly_chart(fig2, use_container_width=True)

# ==========================================
# PAGE 3: SECTOR COMPARISON
# ==========================================
elif page == "Sector Comparison":
    st.title("🏭 Sector Rotation: Growth of $10,000")
    st.markdown("Comparing AI/Tech against traditional sectors (FMCG, Metals, Oil, E-Commerce).")
    
    df_sectors = get_data("SELECT * FROM sector_comparison ORDER BY trade_date")
    df_sectors['trade_date'] = pd.to_datetime(df_sectors['trade_date'])

    fig_sector = px.line(
        df_sectors, x='trade_date', y='cumulative_wealth', color='sector',
        labels={'trade_date': 'Date', 'cumulative_wealth': 'Portfolio Value ($)', 'sector': 'Sector'}
    )
    fig_sector.update_layout(hovermode="x unified")
    st.plotly_chart(fig_sector, use_container_width=True)

# ==========================================
# PAGE 4: TECH ERAS COMPARISON
# ==========================================
elif page == "Tech Eras":
    st.title("🕰️ Market Regimes: The Evolution of Tech")
    st.markdown("Comparing AI (NVDA) against Software (IGV), Internet (QQQ), Hardware (XLK), and Legacy Value (KO).")
    
    df_eras = get_data("SELECT * FROM tech_eras_comparison ORDER BY trade_date")
    df_eras['trade_date'] = pd.to_datetime(df_eras['trade_date'])
    
    st.subheader("💰 Cumulative Growth of $10,000")
    fig_wealth = px.line(df_eras, x='trade_date', y='cumulative_wealth', color='asset')
    fig_wealth.update_layout(hovermode="x unified")
    st.plotly_chart(fig_wealth, use_container_width=True)
    
    st.subheader("⚔️ Relative Strength vs. S&P 500")
    st.markdown("*An upward slope means the sector is outperforming the broader market.*")
    fig_rs = px.line(df_eras, x='trade_date', y='relative_strength', color='asset')
    fig_rs.update_layout(hovermode="x unified")
    st.plotly_chart(fig_rs, use_container_width=True)

# ==========================================
# PAGE 5: INTERACTIVE OPTIONS TERMINAL
# ==========================================
elif page == "Options Pricer":
    import math
    from scipy.stats import norm
    import numpy as np
    
    st.title("📊 Interactive Options Convergence Terminal")
    st.markdown("Drag the sliders to change the market conditions. Watch how the Monte Carlo simulation (random simulation) converges to the Black-Scholes (analytical) price.")
    
    # --- SIDEBAR RANGE SLIDERS ---
    st.sidebar.divider()
    st.sidebar.header("Market Conditions")
    
    S = st.sidebar.slider("Stock Price ($)", min_value=50.0, max_value=300.0, value=130.0, step=1.0)
    K = st.sidebar.slider("Strike Price ($)", min_value=50.0, max_value=300.0, value=140.0, step=1.0)
    days_to_expiry = st.sidebar.slider("Days to Expiry", min_value=1, max_value=365, value=30, step=1)
    T = days_to_expiry / 365
    r = st.sidebar.slider("Risk-Free Rate (%)", min_value=0.0, max_value=15.0, value=5.0, step=0.1) / 100
    sigma = st.sidebar.slider("Volatility (%)", min_value=1.0, max_value=150.0, value=40.0, step=1.0) / 100
    option_type = st.sidebar.selectbox("Option Type", ["call", "put"])
    
    # Simulation size slider is separate so you can watch the "noise" disappear
    st.sidebar.divider()
    st.sidebar.header("Simulation Engine")
    num_sims = st.sidebar.slider("Number of Simulations", min_value=100, max_value=50000, value=5000, step=100)

    # --- MATH ENGINE ---
    def black_scholes(S, K, T, r, sigma, opt_type):
        d1 = (math.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))
        d2 = d1 - sigma * math.sqrt(T)
        if opt_type == "call":
            return S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
        else:
            return K * math.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)

    bs_price = black_scholes(S, K, T, r, sigma, option_type)

    # Finite Difference Greeks
    dS = S * 0.01
    dSigma = 0.01
    dT = 1/365
    fd_delta = (black_scholes(S + dS, K, T, r, sigma, option_type) - black_scholes(S - dS, K, T, r, sigma, option_type)) / (2 * dS)
    fd_gamma = (black_scholes(S + dS, K, T, r, sigma, option_type) - 2*bs_price + black_scholes(S - dS, K, T, r, sigma, option_type)) / (dS ** 2)
    fd_vega = (black_scholes(S, K, T, r, sigma + dSigma, option_type) - bs_price) / dSigma
    fd_theta = (black_scholes(S, K, T - dT, r, sigma, option_type) - bs_price)

    # Monte Carlo Simulation
    np.random.seed(42)
    Z = np.random.standard_normal(num_sims)
    ST = S * np.exp((r - 0.5 * sigma**2) * T + sigma * np.sqrt(T) * Z)
    
    payoffs = np.maximum(ST - K, 0) if option_type == "call" else np.maximum(K - ST, 0)
    mc_price = np.exp(-r * T) * np.mean(payoffs)

    # --- DISPLAY METRICS ---
    st.subheader("Current Valuation")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("BS Price (Analytical)", f"${bs_price:.4f}")
    col2.metric("MC Price (Simulated)", f"${mc_price:.4f}", delta=f"{mc_price - bs_price:.4f} error", delta_color="inverse")
    col3.metric("Delta", f"{fd_delta:.4f}")
    col4.metric("Gamma", f"{fd_gamma:.4f}")
    col5.metric("Theta (1 Day)", f"${fd_theta:.4f}")

    # --- CONVERGENCE PLOT ---
    st.subheader("Convergence Path (The Equilibrium)")
    st.markdown("As the simulation runs, the Monte Carlo price (green) fluctuates due to randomness but eventually converges to the Black-Scholes price (red dotted line).")
    
    running_mean = np.cumsum(payoffs) / np.arange(1, num_sims + 1)
    running_mc_price = np.exp(-r * T) * running_mean
    
    fig_conv = go.Figure()
    fig_conv.add_trace(go.Scatter(y=running_mc_price, mode='lines', name='Monte Carlo Path', line=dict(color='#00CC96', width=2)))
    fig_conv.add_hline(y=bs_price, line_dash="dash", line_color="red", annotation_text="Analytical Equilibrium")
    
    fig_conv.update_layout(
        xaxis_title="Number of Simulations",
        yaxis_title="Option Price ($)",
        xaxis_type="log",
        hovermode="x unified",
        height=400
    )
    st.plotly_chart(fig_conv, use_container_width=True)

    # --- DISTRIBUTION HISTOGRAM ---
    st.subheader("Probability Distribution of Stock Price at Expiry")
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Histogram(x=ST, nbinsx=60, name='Simulated Stock Prices', marker_color='#636EFA', opacity=0.75))
    fig_hist.add_vline(x=K, line_dash="dash", line_color="red", annotation_text="Strike Price (K)")
    
    fig_hist.update_layout(
        xaxis_title="Stock Price at Expiration ($)",
        yaxis_title="Frequency",
        bargap=0.05,
        height=400
    )
    st.plotly_chart(fig_hist, use_container_width=True)
