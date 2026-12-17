import math
from scipy.stats import norm

def black_scholes_greeks(S, K, T, r, sigma, option_type="call"):
    # Calculate d1 and d2
    d1 = (math.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    
    # Calculate Price
    if option_type == "call":
        price = S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
        delta = norm.cdf(d1)
    elif option_type == "put":
        price = K * math.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
        delta = norm.cdf(d1) - 1
    else:
        raise ValueError("Option type must be 'call' or 'put'")
        
    # Calculate Greeks (same for both call and put)
    gamma = norm.pdf(d1) / (S * sigma * math.sqrt(T))
    vega = S * norm.pdf(d1) * math.sqrt(T) / 100 # Divided by 100 for 1% change in vol
    theta = -(S * norm.pdf(d1) * sigma) / (2 * math.sqrt(T)) - r * K * math.exp(-r * T) * (norm.cdf(d2) if option_type == "call" else norm.cdf(-d2))
    theta = theta / 365 # Daily theta
    
    return {
        "Price": price,
        "Delta": delta,
        "Gamma": gamma,
        "Theta": theta,
        "Vega": vega
    }

# Test Scenario (NVDA example)
S = 130.00     # Stock Price
K = 140.00     # Strike Price
T = 30 / 365   # Time to expiry (30 days)
r = 0.05       # Risk-free rate
sigma = 0.40   # Implied Volatility

call_results = black_scholes_greeks(S, K, T, r, sigma, "call")
put_results = black_scholes_greeks(S, K, T, r, sigma, "put")

print("--- CALL OPTION ---")
for key, value in call_results.items():
    print(f"{key}: {value:.4f}")

print("--- PUT OPTION ---")
for key, value in put_results.items():
    print(f"{key}: {value:.4f}")
