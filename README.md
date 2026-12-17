<img width="1912" height="836" alt="Screenshot_20261217_140123" src="https://github.com/user-attachments/assets/e303a36b-8ed9-40d2-8a9c-994f4090ca83" />
<img width="1506" height="591" alt="Screenshot_20261217_140145" src="https://github.com/user-attachments/assets/7231477e-e8c7-452b-9bd6-a4f20bc336c5" />
<img width="1504" height="213" alt="Screenshot_20261217_140155" src="https://github.com/user-attachments/assets/4e59e13f-7440-4c24-8141-91a1fb7c20bd" />
<img width="1521" height="819" alt="Screenshot_20261217_140209" src="https://github.com/user-attachments/assets/9e0753a9-9a84-4b62-a965-540a354fb2b1" />
<img width="1918" height="683" alt="Screenshot_20261217_140221" src="https://github.com/user-attachments/assets/5daa61d9-32b2-40c1-a228-2928d7b2a557" />
<img width="1579" height="717" alt="Screenshot_20261217_140239" src="https://github.com/user-attachments/assets/e2b44d7b-7d27-4be3-b820-e2c76bffa4f0" />
<img width="1918" height="821" alt="Screenshot_20261217_140249" src="https://github.com/user-attachments/assets/6f7bfb8c-6403-46a7-98db-9a4f11bb4792" />
<img width="1526" height="627" alt="Screenshot_20261217_140304" src="https://github.com/user-attachments/assets/55fd485e-89be-42c7-a272-8c8d9e4f8750" />
<img width="1920" height="847" alt="Screenshot_20261217_140324" src="https://github.com/user-attachments/assets/f1c8ccea-7ba9-400c-82ed-7fc2aabcf6c8" />
<img width="1902" height="856" alt="Screenshot_20261217_140341" src="https://github.com/user-attachments/assets/141b997d-b385-4a95-a77b-50e19e27581d" />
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
