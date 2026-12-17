import yfinance as yf
import pandas as pd
import mysql.connector
from mysql.connector import Error

print("1. Downloading Tech Era Data...")
# Sectors mapped to decades
tickers = {
    "AI Boom (2020s)": "NVDA",
    "Cloud/Software (2010s)": "IGV",
    "Internet/Dotcom (2000s)": "QQQ",
    "PC/Hardware (1980s-90s)": "XLK",
    "Legacy/Value": "KO"
}
benchmark = "SPY" # S&P 500 as the benchmark for Relative Strength

# We will download from 2019 to 2024
all_tickers = list(tickers.values()) + [benchmark]
raw_data = yf.download(all_tickers, start="2019-01-01", end="2024-12-31", auto_adjust=True)

print("2. Calculating Cumulative Wealth and Relative Strength...")
final_df = pd.DataFrame()

# Get benchmark data first
bench_df = raw_data.xs(benchmark, level=1, axis=1).copy()
bench_df = bench_df[['Close']].rename(columns={'Close': 'Benchmark_Price'})

for name, ticker in tickers.items():
    df = raw_data.xs(ticker, level=1, axis=1).copy()
    df = df[['Close']].rename(columns={'Close': 'Close_Price'})
    df = df.reset_index()
    
    # Merge with benchmark
    df = pd.merge(df, bench_df, left_on='Date', right_index=True, how='left')
    
    # Cumulative Wealth of $10,000
    df['Daily_Return'] = df['Close_Price'].pct_change().fillna(0)
    df['Cumulative_Wealth'] = 10000 * (1 + df['Daily_Return']).cumprod()
    
    # Relative Strength (Asset Price / Benchmark Price)
    # An increasing line means the asset is outperforming the S&P 500
    df['Relative_Strength'] = df['Close_Price'] / df['Benchmark_Price']
    
    df['Asset'] = name
    df = df[['Date', 'Asset', 'Cumulative_Wealth', 'Relative_Strength']]
    final_df = pd.concat([final_df, df], ignore_index=True)

print("3. Connecting to MySQL...")
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="pattycakes",
        password="pattycakes123",
        database="finance_project"
    )
    cursor = conn.cursor()

    # Re-create the table with the new Relative_Strength column
    cursor.execute("DROP TABLE IF EXISTS tech_eras_comparison")
    cursor.execute("""
        CREATE TABLE tech_eras_comparison (
            trade_date DATE,
            asset VARCHAR(50),
            cumulative_wealth DECIMAL(15,2),
            relative_strength DECIMAL(10,4),
            PRIMARY KEY (trade_date, asset)
        )
    """)

    sql = "INSERT INTO tech_eras_comparison (trade_date, asset, cumulative_wealth, relative_strength) VALUES (%s, %s, %s, %s)"
    data_to_insert = []
    for index, row in final_df.iterrows():
        if pd.notna(row['Relative_Strength']):
            data_to_insert.append((
                row['Date'].strftime('%Y-%m-%d'),
                row['Asset'],
                float(row['Cumulative_Wealth']),
                float(row['Relative_Strength'])
            ))
        
    cursor.executemany(sql, data_to_insert)
    conn.commit()
    print(f"✅ Success! Uploaded {cursor.rowcount} rows.")

except Error as e:
    print("❌ Database Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()
