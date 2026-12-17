import pandas as pd
import yfinance as yf
import mysql.connector
from mysql.connector import Error
import numpy as np

print("1. Connecting to MySQL to get stock data...")
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="pattycakes",
        password="pattycakes123", # YOUR PASSWORD
        database="finance_project"
    )
    
    # Read the daily stock data we uploaded earlier
    query = "SELECT trade_date, ticker, close_price FROM ai_stocks_daily"
    df = pd.read_sql(query, conn)
    
    print("2. Calculating Stock Metrics...")
    # Convert date to datetime and sort
    df['trade_date'] = pd.to_datetime(df['trade_date'])
    df = df.sort_values(by=['ticker', 'trade_date'])
    
    # We need to calculate metrics for each stock individually
    metrics_list = []
    
    for ticker in df['ticker'].unique():
        # Get data for just one stock
        stock_df = df[df['ticker'] == ticker].copy()
        
        # Calculate Daily Returns
        stock_df['daily_return'] = stock_df['close_price'].pct_change()
        
        # Total Return (First day to Last day)
        first_price = stock_df['close_price'].iloc[0]
        last_price = stock_df['close_price'].iloc[-1]
        total_return = ((last_price - first_price) / first_price) * 100
        
        # Volatility (Annualized Standard Deviation of daily returns)
        # We multiply by sqrt(252) because there are ~252 trading days in a year
        volatility = stock_df['daily_return'].std() * np.sqrt(252) * 100
        
        # Max Drawdown (The biggest drop from a peak to a trough)
        rolling_max = stock_df['close_price'].cummax()
        drawdown = (stock_df['close_price'] - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100
        
        metrics_list.append({
            'ticker': ticker,
            'total_return_pct': round(total_return, 2),
            'volatility_pct': round(volatility, 2),
            'max_drawdown_pct': round(max_drawdown, 2)
        })
    
    metrics_df = pd.DataFrame(metrics_list)
    print("\nCalculated Metrics:")
    print(metrics_df)
    
    print("\n3. Uploading Metrics to MySQL...")
    cursor = conn.cursor()
    
    # Clear old metrics
    cursor.execute("TRUNCATE TABLE ai_stock_metrics")
    
    # Insert new metrics
    sql = "INSERT INTO ai_stock_metrics (ticker, total_return_pct, volatility_pct, max_drawdown_pct) VALUES (%s, %s, %s, %s)"
    for index, row in metrics_df.iterrows():
        cursor.execute(sql, (row['ticker'], row['total_return_pct'], row['volatility_pct'], row['max_drawdown_pct']))
    
    conn.commit()
    print("✅ Metrics uploaded successfully!")

except Error as e:
    print("❌ Database Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

print("\n4. Downloading US 10-Year Treasury Yield (^TNX)...")
# The ticker ^TNX is the US 10-Year Treasury Yield. 
# It is a key macroeconomic indicator that affects tech stocks.
tnx = yf.download("^TNX", start="2019-01-01", end="2024-12-31")
tnx = tnx[['Close']].reset_index()
tnx.rename(columns={'Date': 'trade_date', 'Close': 'treasury_yield'}, inplace=True)
tnx['trade_date'] = pd.to_datetime(tnx['trade_date']).dt.strftime('%Y-%m-%d')

# Save to CSV for now (we will use it in the dashboard)
tnx.to_csv('treasury_yield.csv', index=False)
print("✅ Treasury data saved to treasury_yield.csv!")
