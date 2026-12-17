import pandas as pd
import mysql.connector
from mysql.connector import Error

print("1. Reading the CSV file...")
df = pd.read_csv('ai_stocks_clean.csv')

df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')

print("2. Connecting to MySQL...")
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="pattycakes",
        password="pattycakes123",
        database="finance_project"
    )
    cursor = conn.cursor()

    print("3. Clearing old data (if any)...")
    cursor.execute("TRUNCATE TABLE ai_stocks_daily")

    print("4. Uploading rows to MySQL...")
sql = """
    INSERT INTO ai_stocks_daily (trade_date, ticker, close_price, volume) 
    VALUES (%s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE 
    close_price = VALUES(close_price), 
    volume = VALUES(volume)
"""

    data_to_insert = []
    for index, row in df.iterrows():
        # Fill NaN volume with 0, then convert to int
        volume = row['Volume']
        if pd.isna(volume):
            volume = 0
        else:
            volume = int(volume)

        data_to_insert.append((
            row['Date'],
            row['Ticker'],
            float(row['Close_Price']),
            volume
        ))

    cursor.executemany(sql, data_to_insert)
    conn.commit()

    print(f"✅ Success! Uploaded {cursor.rowcount} rows to the database.")

except Error as e:
    print("❌ Database Error:", e)

finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()
