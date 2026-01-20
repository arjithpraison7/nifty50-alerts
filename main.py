import yfinance as yf
import pandas as pd
import numpy as np
from ta.trend import EMAIndicator
from ta.momentum import RSIIndicator
import smtplib
from email.mime.text import MIMEText

# ---------------- User Settings ----------------
TO_EMAIL = "arjithpraison@gmail.com"
FROM_EMAIL = "tamilchristianworldsongs@gmail.com"
EMAIL_PASSWORD = "16Alwin#"  # Gmail App password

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

# ---------------- Download NIFTY ----------------
nifty = yf.download("^NSEI", period="2y", interval="1d", progress=False)
nifty_close = nifty["Close"].to_numpy().reshape(-1)

# ---------------- Email Function ----------------
def send_email(subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = FROM_EMAIL
    msg["To"] = TO_EMAIL
    server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
    server.login(FROM_EMAIL, EMAIL_PASSWORD)
    server.send_message(msg)
    server.quit()

# ---------------- Scanner ----------------
def check_stock(symbol):
    df = yf.download(symbol, period="2y", interval="1d", progress=False)
    if df is None or len(df) < 250:
        return False, None

    close = df["Close"].to_numpy().reshape(-1)
    high = df["High"].to_numpy().reshape(-1)
    low = df["Low"].to_numpy().reshape(-1)
    openp = df["Open"].to_numpy().reshape(-1)
    volume = df["Volume"].to_numpy().reshape(-1)

    ema20 = EMAIndicator(pd.Series(close), 20).ema_indicator().to_numpy()
    ema50 = EMAIndicator(pd.Series(close), 50).ema_indicator().to_numpy()
    ema200 = EMAIndicator(pd.Series(close), 200).ema_indicator().to_numpy()
    rsi = RSIIndicator(pd.Series(close), 14).rsi().to_numpy()
    avg_vol = pd.Series(volume).rolling(20).mean().to_numpy()
    high20 = pd.Series(close).rolling(20).max().to_numpy()

    i = -1  # latest day
    c = float(close[i])
    o = float(openp[i])
    e20 = float(ema20[i])
    e50 = float(ema50[i])
    e200 = float(ema200[i])
    r = float(rsi[i])
    v = float(volume[i])
    av = float(avg_vol[i])
    h20 = float(high20[i])

    # Skip NaNs
    if np.isnan([c,o,e20,e50,e200,r,v,av,h20]).any():
        return False, None

    # Relative strength vs NIFTY
    stock_ret = (c - close[i-20]) / close[i-20]
    nifty_ret = (nifty_close[i] - nifty_close[i-20]) / nifty_close[i-20]

    candle_size = abs(c - o)/c

    # ----------- STRICT ENTRY CONDITION -----------
    if (
        c > e20 > e50 > e200
        and 60 < r < 72
        and v > 2*av
        and c >= h20*0.995
        and stock_ret > nifty_ret
        and candle_size < 0.04
    ):
        body = (
            f"Stock {symbol} bullish setup detected today!\n"
            f"Price: {c}\nRSI: {r:.2f}\nVolume: {v}\n"
            f"20 EMA: {e20:.2f}, 50 EMA: {e50:.2f}, 200 EMA: {e200:.2f}"
        )
        return True, body

    return False, None

# ---------------- Run Scanner ----------------
alerts = []
for sym in symbols:
    match, message = check_stock(sym)
    if match:
        alerts.append(message)

if alerts:
    send_email("NIFTY50 Bullish Alerts", "\n\n".join(alerts))
