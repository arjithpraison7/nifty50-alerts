import yfinance as yf
import pandas as pd
import numpy as np
from ta.trend import EMAIndicator
from ta.momentum import RSIIndicator
import matplotlib.pyplot as plt

# ---------------- Symbols ----------------

symbols = [
    "RELIANCE.NS","TCS.NS","INFY.NS","HDFCBANK.NS","ICICIBANK.NS",
    "SBIN.NS","ITC.NS","LT.NS","AXISBANK.NS","KOTAKBANK.NS",
    "HINDUNILVR.NS","BHARTIARTL.NS","ASIANPAINT.NS","MARUTI.NS",
    "SUNPHARMA.NS","TITAN.NS","ULTRACEMCO.NS","WIPRO.NS","ONGC.NS",
    "BAJFINANCE.NS","BAJAJFINSV.NS","POWERGRID.NS","NTPC.NS","M&M.NS",
    "TATASTEEL.NS","JSWSTEEL.NS","INDUSINDBK.NS","HCLTECH.NS",
    "TECHM.NS","COALINDIA.NS","ADANIENT.NS","ADANIPORTS.NS",
    "GRASIM.NS","HEROMOTOCO.NS","DIVISLAB.NS","DRREDDY.NS",
    "CIPLA.NS","BPCL.NS","EICHERMOT.NS","BRITANNIA.NS",
    "APOLLOHOSP.NS","SBILIFE.NS","TATACONSUM.NS",
    "UPL.NS","HDFCLIFE.NS","LTIM.NS","PIDILITIND.NS",
    "TRENT.NS","HAVELLS.NS"
]

# ---------------- Load NIFTY for Relative Strength ----------------

print("Downloading NIFTY data...")
nifty = yf.download("^NSEI", period="2y", interval="1d", progress=False)
nifty_close = nifty["Close"].to_numpy().reshape(-1)

# ---------------- Backtest Function ----------------

def backtest_stock(symbol):
    df = yf.download(symbol, period="2y", interval="1d", progress=False)

    if df is None or len(df) < 250:
        return []

    close = df["Close"].to_numpy().reshape(-1)
    high = df["High"].to_numpy().reshape(-1)
    low = df["Low"].to_numpy().reshape(-1)
    volume = df["Volume"].to_numpy().reshape(-1)
    openp = df["Open"].to_numpy().reshape(-1)

    # Indicators
    ema20 = EMAIndicator(pd.Series(close), window=20).ema_indicator().to_numpy()
    ema50 = EMAIndicator(pd.Series(close), window=50).ema_indicator().to_numpy()
    ema200 = EMAIndicator(pd.Series(close), window=200).ema_indicator().to_numpy()
    rsi = RSIIndicator(pd.Series(close), window=14).rsi().to_numpy()

    avg_vol = pd.Series(volume).rolling(20).mean().to_numpy()
    high20 = pd.Series(close).rolling(20).max().to_numpy()

    trades = []

    for i in range(220, len(close) - 20):

        c = float(close[i])
        o = float(openp[i])
        e20 = float(ema20[i])
        e50 = float(ema50[i])
        e200 = float(ema200[i])
        r = float(rsi[i])
        v = float(volume[i])
        av = float(avg_vol[i])
        h20 = float(high20[i])

        # Skip NaN rows
        if np.isnan([c, o, e20, e50, e200, r, v, av, h20]).any():
            continue

        # Relative strength vs NIFTY
        if i < 20 or i >= len(nifty_close):
            continue

        stock_ret = (close[i] - close[i-20]) / close[i-20]
        nifty_ret = (nifty_close[i] - nifty_close[i-20]) / nifty_close[i-20]

        # Candle filter
        candle_size = abs(c - o) / c

        # ----------- STRICT ENTRY CONDITION -----------
        if (
            c > e20 > e50 > e200           # Strong trend
            and 60 < r < 72                # Strong momentum
            and v > 2.0 * av               # Strong volume
            and c >= h20 * 0.995           # Proper breakout
            and stock_ret > nifty_ret      # Outperforming market
            and candle_size < 0.04         # Not chasing
        ):

            entry = c

            future_high = float(np.max(high[i+1:i+21]))
            future_low = float(np.min(low[i+1:i+21]))
            future_close = float(close[i+20])

            target = entry * 1.10
            stop = entry * 0.95

            if future_low <= stop:
                exit_price = stop
            elif future_high >= target:
                exit_price = target
            else:
                exit_price = future_close

            ret = (exit_price - entry) / entry * 100
            trades.append(ret)

    return trades


# ---------------- Run Backtest ----------------

print("\nRunning stricter backtest on NIFTY stocks...\n")

all_trades = []

for sym in symbols:
    print(f"Testing {sym}...")
    t = backtest_stock(sym)
    all_trades.extend(t)

trades = np.array(all_trades)

if len(trades) == 0:
    print("No trades generated.")
    exit()

win_rate = (trades > 0).mean() * 100
avg_return = trades.mean()
profit_factor = trades[trades > 0].sum() / abs(trades[trades < 0].sum())
best_trade = trades.max()
worst_trade = trades.min()

print("\n================ BACKTEST RESULTS ================")
print(f"Total trades   : {len(trades)}")
print(f"Win rate       : {win_rate:.2f}%")
print(f"Avg return     : {avg_return:.2f}%")
print(f"Profit factor  : {profit_factor:.2f}")
print(f"Best trade     : {best_trade:.2f}%")
print(f"Worst trade    : {worst_trade:.2f}%")
print("==================================================")

# ---------------- Equity Curve ----------------

equity = np.cumsum(trades)

plt.figure(figsize=(10,5))
plt.plot(equity)
plt.title("Improved Swing Strategy Equity Curve")
plt.xlabel("Trades")
plt.ylabel("Cumulative Return (%)")
plt.grid(True)
plt.show()
