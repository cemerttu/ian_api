import os
import time
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from dotenv import load_dotenv

from indicator import add_indicators, get_ema_signal
from ai_filter import extract_features, ai_allow_trade, record_trade, train_model
from news_filter import news_block_active
from session_filter import session_allowed

load_dotenv()

# ===================== CONFIG =======================
API_KEY = os.getenv("INFOWAY_API_KEY")
SYMBOL = "EURUSD"
TIMEFRAME = "1m"  # API Format
CANDLE_FETCH = 200
LOOP_SLEEP = 10   # API Rate limit safety (10 seconds)

TRADE_LOG = "bo_trades.csv"

# ===================== API FETCH =====================
def fetch_api_data(symbol, interval, limit):
    url = f"https://data.infoway.io/forex/kline"
    params = {
        "symbol": symbol,
        "klinetype": 1, # 1 for 1-minute
        "limit": limit,
        "apikey": API_KEY
    }
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data.get("code") == 200:
            df = pd.DataFrame(data['data'])
            # Standardize column names for indicator.py
            df.rename(columns={'t': 'time', 'o': 'open', 'h': 'high', 'l': 'low', 'c': 'close', 'v': 'tick_volume'}, inplace=True)
            return df
        return None
    except Exception as e:
        print(f"API Error: {e}")
        return None

# ===================== MAIN LOOP =====================
print("SCALPER BOT (API MODE) STARTED")

while True:
    df = fetch_api_data(SYMBOL, TIMEFRAME, CANDLE_FETCH)
    
    if df is not None and len(df) > 50:
        df = add_indicators(df)
        signal = get_ema_signal(df)
        
        # Check logic
        if signal:
            if not session_allowed():
                print("⏰ SESSION BLOCK")
            elif news_block_active(SYMBOL):
                print("📰 NEWS BLOCK")
            else:
                features = extract_features(df)
                if ai_allow_trade(features):
                    print(f"🚀 {signal} TRADE PLACED AT {df.iloc[-1]['close']}")
                    # Logic to send trade to your BROKER API goes here
                else:
                    print("🤖 AI BLOCKED")

    time.sleep(LOOP_SLEEP)