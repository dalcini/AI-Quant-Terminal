#!/bin/bash

# ==========================================
# AI Stock Market Data Pipeline Automation
# ==========================================

echo "🚀 Starting the Data Pipeline..."

# 1. Activate the virtual environment
echo "🔄 Activating Python Environment..."
source ~/project_env/bin/activate

# 2. Download the latest data
echo "📥 Downloading latest stock data..."
python3 ai_data_download.py

# 3. Load the daily data into MySQL
echo "🗄️  Loading daily prices into MySQL..."
python3 load_ai_data.py

# 4. Calculate metrics
echo "📊 Calculating risk and return metrics..."
python3 ai_analytics.py

# 5. Load macro data (Treasury Yields)
echo "🏦 Updating macroeconomic data..."
python3 load_macro_data.py

# 6. Update Sector Data
echo "🏭 Updating sector comparison data..."
python3 sector_comparison.py

# 7. Update Tech Era Data
echo "💻 Updating tech era comparison data..."
python3 tech_eras_comparison.py

# 8. Run the Alert System
echo "🚨 Checking for significant market moves..."
python3 alert_system.py

echo "✅ Pipeline complete! Your database is up to date."
echo "💡 To view the dashboard, run: streamlit run ai_dashboard.py"
