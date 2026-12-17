import yfinance as yf
import pandas as pd

print("1. Downloading AI Stock Data (2019 to 2024)...")

# Define the tickers for the top AI companies
tickers = ["NVDA", "MSFT", "GOOGL", "AMD", "PLTR"]

# Download the data using yfinance
# auto_adjust=True handles stock splits and dividends automatically
raw_data = yf.download(tickers, start="2019-01-01", end="2024-12-31", auto_adjust=True)

print("2. Cleaning and formatting the data...")

# yfinance returns a multi-level column structure (e.g., 'Close', 'NVDA').
# We want a clean table with columns: Date, Ticker, Close_Price, Volume
all_stocks_df = pd.DataFrame()

for ticker in tickers:
    # Extract the data for one ticker at a time
    df = raw_data.xs(ticker, level=1, axis=1).copy()
    
    # Add a column for the ticker name
    df['Ticker'] = ticker
    
    # Reset the index so 'Date' becomes a regular column
    df = df.reset_index()
    
    # Keep only the columns we need
    df = df[['Date', 'Ticker', 'Close', 'Volume']]
    
    # Rename columns to match our SQL database schema
    df.rename(columns={'Close': 'Close_Price', 'Volume': 'Volume'}, inplace=True)
    
    # Append to our master dataframe
    all_stocks_df = pd.concat([all_stocks_df, df], ignore_index=True)

# Sort by Date and Ticker
all_stocks_df = all_stocks_df.sort_values(by=['Date', 'Ticker']).reset_index(drop=True)

print("3. Saving to CSV...")
# Save the clean data to a CSV file
all_stocks_df.to_csv('ai_stocks_clean.csv', index=False)

print(f"✅ Success! Downloaded {len(all_stocks_df)} rows of data.")
print(all_stocks_df.head())
