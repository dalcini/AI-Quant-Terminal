import streamlit as st
import math
from scipy.stats import norm
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Options Pricer", layout="wide")
st.title("📊 Black-Scholes Options Pricer")
st.markdown("Adjust the parameters in the sidebar to see the theoretical price and the Greeks change in real-time.")

# --- THE MATH ENGINE ---
def black_scholes_greeks(S, K, T, r, sigma, option_type="call"):
    d1 = (math.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    
    if option_type == "call":
        price = S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
        delta = norm.cdf(d1)
    elif option_type == "put":
        price = K * math.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
        delta = norm.cdf(d1) - 1
        
    gamma = norm.pdf(d1) / (S * sigma * math.sqrt(T))
    vega = S * norm.pdf(d1) * math.sqrt(T) / 100 
    theta = -(S * norm.pdf(d1) * sigma) / (2 * math.sqrt(T)) - r * K * math.exp(-r * T) * (norm.cdf(d2) if option_type == "call" else norm.cdf(-d2))
    theta = theta / 365 
    
    return price, delta, gamma, theta, vega

# --- SIDEBAR INPUTS ---
st.sidebar.header("Option Parameters")
S = st.sidebar.number_input("Current Stock Price ($)", value=130.0, step=1.0)
K = st.sidebar.number_input("Strike Price ($)", value=140.0, step=1.0)
days_to_expiry = st.sidebar.slider("Days to Expiry", 1, 365, 30)
T = days_to_expiry / 365
r = st.sidebar.slider("Risk-Free Rate (%)", 0.0, 10.0, 5.0) / 100
sigma = st.sidebar.slider("Implied Volatility (%)", 1.0, 100.0, 40.0) / 100
option_type = st.sidebar.selectbox("Option Type", ["call", "put"])

# --- CALCULATE ---
price, delta, gamma, theta, vega = black_scholes_greeks(S, K, T, r, sigma, option_type)

# --- DISPLAY METRICS ---
st.subheader(f"{option_type.capitalize()} Option Theoretical Price")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Price", f"${price:.2f}")
col2.metric("Delta", f"{delta:.3f}")
col3.metric("Gamma", f"{gamma:.3f}")
col4.metric("Theta (Daily)", f"{theta:.3f}")
col5.metric("Vega", f"{vega:.3f}")

st.divider()

# --- PAYOFF DIAGRAM (Profit/Loss at Expiration) ---
st.subheader("Payoff Diagram at Expiration")
st.markdown("This chart shows your profit/loss at expiration based on the stock price. (Assumes you bought the option).")

# Generate a range of stock prices from -30% to +30% of current price
stock_prices = np.linspace(S * 0.7, S * 1.3, 100)
payoffs = []

for s in stock_prices:
    if option_type == "call":
        payoff = max(s - K, 0) - price
    else:
        payoff = max(K - s, 0) - price
    payoffs.append(payoff)

fig = go.Figure()
fig.add_trace(go.Scatter(x=stock_prices, y=payoffs, mode='lines', name='P/L', line=dict(color='#00CC96', width=3)))
fig.add_hline(y=0, line_dash="dot", line_color="white")
fig.add_vline(x=S, line_dash="dash", line_color="blue", annotation_text="Current Price")
fig.add_vline(x=K, line_dash="dash", line_color="red", annotation_text="Strike Price")

fig.update_layout(
    xaxis_title="Stock Price at Expiration ($)",
    yaxis_title="Profit / Loss ($)",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)
