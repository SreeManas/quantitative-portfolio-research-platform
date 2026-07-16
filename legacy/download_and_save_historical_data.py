import yfinance as yf
import pandas as pd

# Set your date range
START_DATE = "2009-01-01"
END_DATE = "2024-12-31"
OUTPUT_CSV = "historical_data_2009_2024.csv"

# Download historical data for Gold, NIFTY, SPX, INR/USD
print("Downloading Gold (GC=F)...")
gold = yf.download("GC=F", start=START_DATE, end=END_DATE)
print("Downloading NIFTY (^NSEI)...")
nifty = yf.download("^NSEI", start=START_DATE, end=END_DATE)
print("Downloading SPX (^GSPC)...")
spx = yf.download("^GSPC", start=START_DATE, end=END_DATE)
print("Downloading INR/USD (INR=X)...")
fx = yf.download("INR=X", start=START_DATE, end=END_DATE)

# Combine and align data
print("Combining data...")
df = pd.concat([
    gold['Close'].squeeze().rename('GOLD'),
    nifty['Close'].squeeze().rename('NIFTY_INR'),
    spx['Close'].squeeze().rename('SPX'),
    fx['Close'].squeeze().rename('INR_PER_USD')
], axis=1)
df = df.dropna()

# Convert NIFTY from INR to USD
df['NIFTY'] = df['NIFTY_INR'] / df['INR_PER_USD']
df = df[['GOLD', 'NIFTY', 'SPX']]

# Save to CSV
df.to_csv(OUTPUT_CSV)
print(f"Data saved to {OUTPUT_CSV}")
