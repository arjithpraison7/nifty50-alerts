import yfinance as yf
import pandas as pd
import numpy as np
from ta.trend import EMAIndicator
from ta.momentum import RSIIndicator

# NIFTY 50 symbols (Yahoo Finance format)
nifty50 = [
    "RELIANCE.NS","TCS.NS","INFY.NS","HDFCBANK.NS","ICICIBANK.NS",
    "SBIN.NS","ITC.NS","LT.NS","AXISBANK.NS","KOTAKBANK.NS",
    "HINDUNILVR.NS","BHARTIARTL.NS","ASIANPAINT.NS","MARUTI.NS",
    "SUNPHARMA.NS","TITAN.NS","ULTRACEMCO.NS","WIPRO.NS","ONGC.NS",
    "BAJFINANCE.NS","BAJAJFINSV.NS","POWERGRID.NS","NTPC.NS","M&M.NS",
    "TATASTEEL.NS","JSWSTEEL.NS","INDUSINDBK.NS","HCLTECH.NS",
    "TECHM.NS","COALINDIA.NS","ADANIENT.NS","ADANIPORTS.NS",
    "GRASIM.NS","HEROMOTOCO.NS","DIVISLAB.NS","DRREDDY.NS",
    "CIPLA.NS","BPCL.NS","EICHERMOT.NS","BRITANNIA.NS",
    "APOLLOHOSP.NS","SBILIFE.NS","TATACONSUM.NS","TMCV.NS",
    "UPL.NS","HDFCLIFE.NS","LTIM.NS","PIDILITIND.NS",
    "TRENT.NS","HAVELLS.NS"
]

def bullish_scan(symbol):
    try:
        df = yf.download(symbol, period="6mo", interval="1d", progress=False)
        if len(df) < 200:
            return None

        close = df["Close"]
        volume = df["Volume"]

        # Indicators
        ema50 = EMAIndicator(close, 50).ema_indicator()
        ema200 = EMAIndicator(close, 200).ema_indicator()
        rsi = RSIIndicator(close, 14).rsi()

        latest = df.iloc[-1]

        # Conditions
        price_above_emas = latest["Close"] > ema50.iloc[-1] > ema200.iloc[-1]
        rsi_bullish = 55 < rsi.iloc[-1] < 70
        volume_breakout = latest["Volume"] > volume.tail(20).mean() * 1.5
        breakout = latest["Close"] > close.tail(20).max() * 0.99

        if all([price_above_emas, rsi_bullish, volume_breakout, breakout]):
            return {
                "Stock": symbol.replace(".NS",""),
                "Close": round(latest["Close"],2),
                "RSI": round(rsi.iloc[-1],1),
                "Volume xAvg": round(latest["Volume"] / volume.tail(20).mean(),2)
            }

    except:
        return None


results = []

print("\nScanning NIFTY 50 for bullish swing candidates...\n")

for stock in nifty50:
    res = bullish_scan(stock)
    if res:
        results.append(res)

df_results = pd.DataFrame(results)

if df_results.empty:
    print("No strong bullish setups today.")
else:
    print(df_results.sort_values(by="RSI", ascending=False).to_string(index=False))
