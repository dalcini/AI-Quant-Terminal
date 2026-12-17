import pandas as pd
import mysql.connector
from mysql.connector import Error

print("1. Connecting to MySQL...")
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="pattycakes",
        password="pattycakes123", # YOUR PASSWORD
        database="finance_project"
    )
    cursor = conn.cursor()

    # Create a table for the macro data
    print("2. Creating macro table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS macro_treasury_yield (
            trade_date DATE PRIMARY KEY,
            treasury_yield DECIMAL(6,2)
        )
    """)
    cursor.execute("TRUNCATE TABLE macro_treasury_yield")

    print("3. Loading Treasury data...")
    df = pd.read_csv('treasury_yield.csv')

    # Format the date
    df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y-%m-%d')

    sql = "INSERT INTO macro_treasury_yield (trade_date, treasury_yield) VALUES (%s, %s)"

    data_to_insert = []
    for index, row in df.iterrows():
        try:
            # This will fail on the '^TNX' header row and skip it
            yield_val = float(row['treasury_yield'])
            data_to_insert.append((row['trade_date'], yield_val))
        except ValueError:
            continue # Skip the header row
    cursor.executemany(sql, data_to_insert)
    conn.commit()

    print(f"✅ Success! Uploaded {cursor.rowcount} days of Treasury Yield data.")

except Error as e:
    print("❌ Database Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()
