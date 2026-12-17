import yfinance as yf
import pandas as pd
import requests

# --- TELEGRAM SETTINGS ---
TELEGRAM_TOKEN = "9244843146:AAH3W_ItJF23rOcUOL1HgCONe7iBfChTMl4" # Paste the full token from BotFather
CHAT_ID = "1524540063"             # Your chat ID

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            print("✅ Telegram message sent successfully!")
        else:
            print(f"❌ Telegram Error: {response.text}")
    except Exception as e:
        print("❌ Failed to connect to Telegram:", e)

print("🚨 Checking for market anomalies...")
tickers = ["NVDA", "MSFT", "GOOGL", "AMD", "PLTR"]
data = yf.download(tickers, period="5d")
daily_returns = data['Close'].pct_change() * 100
latest_returns = daily_returns.iloc[-1]
latest_date = daily_returns.index[-1].strftime('%Y-%m-%d')

alert_triggered = False
alert_message = f"📊 *AI Stock Alert ({latest_date})*\n\n"

for ticker in tickers:
    change = latest_returns[ticker]
    if abs(change) >= 2.0:
        alert_triggered = True
        emoji = "📈" if change > 0 else "📉"
        alert_message += f"{emoji} *{ticker}*: {change:.2f}%\n"

if alert_triggered:
    alert_message += "\n🔥 *Action Required: Significant movement detected.*"
    print(alert_message)
    send_telegram_message(alert_message) # This triggers the Telegram send
else:
    print("✅ No major anomalies detected today.")
