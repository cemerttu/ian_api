import pandas as pd
import numpy as np

def add_indicators(df):
    df = df.copy()
    df["EMA20"] = df["close"].ewm(span=20, adjust=False).mean()
    df["EMA50"] = df["close"].ewm(span=50, adjust=False).mean()

    # RSI
    delta = df["close"].diff()
    df["RSI"] = 100 - (100 / (1 + (delta.where(delta > 0, 0).rolling(14).mean() / 
                                  -delta.where(delta < 0, 0).rolling(14).mean())))

    # ATR
    tr = pd.concat([df["high"]-df["low"], (df["high"]-df["close"].shift()).abs(), (df["low"]-df["close"].shift()).abs()], axis=1).max(axis=1)
    df["ATR"] = tr.rolling(14).mean()
    df["ATR_MA"] = df["ATR"].rolling(14).mean()

    # Swing levels
    df["SwingHigh"] = df["high"].rolling(5).max()
    df["SwingLow"] = df["low"].rolling(5).min()
    return df

def get_ema_signal(df):
    # Logic from your original file...
    # (Reversal, Pullback, and Breakout checks)
    return "BUY" if df.iloc[-1]['close'] > df.iloc[-1]['EMA20'] else None # Simplified Example