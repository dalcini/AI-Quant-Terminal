import yfinance as yf
import pandas as pd
import mysql.connector
from mysql.connector import Error

print("1. Downloading Sector ETF Data...")
# Dictionary of Sectors and their ETF tickers
sectors = {
    "AI / Tech (QQQ)": "QQQ",
    "IT & Software (IGV)": "IGV",
    "FMCG (XLP)": "XLP",
    "E-Commerce (IBUY)": "IBUY",
    "Metals & Mining (XME)": "XME",
    "Oil & Gas (XLE)": "XLE"
}

# Download all data at once
tickers = list(sectors.values())
raw_data = yf.download(tickers, start="2019-01-01", end="2024-12-31", auto_adjust=True)

# Clean the data
all_sectors_df = pd.DataFrame()
for name, ticker in sectors.items():
    df = raw_data.xs(ticker, level=1, axis=1).copy()
    df['Sector'] = name
    df['Ticker'] = ticker
    df = df.reset_index()
    df = df[['Date', 'Sector', 'Ticker', 'Close']]
    df.rename(columns={'Close': 'Close_Price'}, inplace=True)
    all_sectors_df = pd.concat([all_sectors_df, df], ignore_index=True)

all_sectors_df = all_sectors_df.sort_values(by=['Date', 'Ticker']).reset_index(drop=True)

print("2. Calculating Cumulative Growth...")
# We want to see the growth of $10,000 invested at the start
growth_df = pd.DataFrame()

for ticker in all_sectors_df['Ticker'].unique():
    temp_df = all_sectors_df[all_sectors_df['Ticker'] == ticker].copy()
    
    # Calculate daily returns
    temp_df['Daily_Return'] = temp_df['Close_Price'].pct_change().fillna(0)
    
    # Calculate cumulative growth of $10,000
    # (1 + return).cumprod() multiplies the returns over time
    temp_df['Cumulative_Wealth'] = 10000 * (1 + temp_df['Daily_Return']).cumprod()
    
    growth_df = pd.concat([growth_df, temp_df], ignore_index=True)

print("3. Connecting to MySQL...")
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="pattycakes",
        password="pattycakes123", # YOUR PASSWORD
        database="finance_project"
    )
    cursor = conn.cursor()

    # Create the table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sector_comparison (
            id INT AUTO_INCREMENT PRIMARY KEY,
            trade_date DATE,
            sector VARCHAR(50),
            ticker VARCHAR(10),
            close_price DECIMAL(10,2),
            cumulative_wealth DECIMAL(15,2),
            UNIQUE KEY unique_sector (trade_date, ticker)
        )
    """)
    cursor.execute("TRUNCATE TABLE sector_comparison")

    print("4. Uploading to MySQL...")
    sql = "INSERT IGNORE INTO sector_comparison (trade_date, sector, ticker, close_price, cumulative_wealth) VALUES (%s, %s, %s, %s, %s)"
    
    data_to_insert = []
    for index, row in growth_df.iterrows():
        data_to_insert.append((
            row['Date'].strftime('%Y-%m-%d'),
            row['Sector'],
            row['Ticker'],
            float(row['Close_Price']),
            float(row['Cumulative_Wealth'])
        ))
        
    cursor.executemany(sql, data_to_insert)
    conn.commit()
    print(f"✅ Success! Uploaded {cursor.rowcount} rows of sector data.")

except Error as e:
    print("❌ Database Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()
