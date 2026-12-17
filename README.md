# 🤖 AI Quant Terminal

An automated macro-financial and quantitative analysis dashboard built with Python, MySQL, and Streamlit.

## Features
1. **Automated ETL Pipeline (Shell + Cron):**
   - Pulls daily equity data (`NVDA`, `MSFT`, `GOOGL`, `AMD`, `PLTR`), sector ETFs, US 10Y Treasury yields, and 5-year tech era comparisons via `yfinance`.
   - Cleans and loads into MySQL.
2. **Macro & Sector Dashboards:**
   - Executive Summary (KPI metrics, 5-year sector winner chart, macro narrative).
   - AI Stock Deep Dive (Today's Movers, Stock Price vs. Treasury Yield, Risk vs. Reward scatter, Correlation heatmap).
   - Sector Rotation ($10k cumulative wealth across AI/Tech, IT, FMCG, E-Commerce, Metals, Oil & Gas).
   - Tech Eras (AI vs Cloud Software vs Internet vs PC Hardware vs Legacy Value — Cumulative Wealth and Relative Strength vs S&P 500).
3. **Interactive Options Pricer:**
   - Analytical Black-Scholes pricing + Finite-Difference Greeks (Delta, Gamma, Vega, Theta).
   - Monte Carlo simulation (Geometric Brownian Motion) with live convergence chart to Black-Scholes equilibrium.
   - Payoff distribution histogram and profit/loss diagram.
4. **Real-Time Alerts:**
   - Telegram Bot integration sends a push notification when any AI stock moves >2% in a session.

## Tech Stack
Python, Pandas, NumPy, SciPy, MySQL, Streamlit, Plotly, yFinance, Telegram Bot API, Bash, Cron.

## Run the Pipeline
```bash
cd ~/AI_Quant_Terminal
./run_pipeline.sh
streamlit run dashboard/ai_dashboard.py
**
## Project Structure**

AI_Quant_Terminal/
├── data/
├── src/
│   ├── ai_data_download.py
│   ├── load_ai_data.py
│   ├── ai_analytics.py
│   ├── load_macro_data.py
│   ├── sector_comparison.py
│   ├── tech_eras_comparison.py
│   ├── alert_system.py
│   └── options_pricer.py
├── dashboard/
│   └── ai_dashboard.py
├── run_pipeline.sh
└── requirements.txt
