import requests
import pandas as pd
import os
import json
from dotenv import load_dotenv

load_dotenv()
# Note: iTick/AllTick usually call their key 'token' in the code
API_KEY = os.getenv("INFOWAY_API_KEY")

def get_bulk_historical(symbol="EURUSD", limit=500):
    # CORRECTED URL for Forex/Crypto/Commodities
    url = "https://quote.alltick.co/quote-b-api/kline"
    
    # AllTick requires a specific JSON object inside the 'query' parameter
    query_data = {
        "trace": "export_request_001",
        "data": {
            "code": symbol,
            "kline_type": 1,        # 1 = 1-minute
            "kline_timestamp_end": 0, # 0 = newest data
            "query_kline_num": limit,
            "adjust_type": 0
        }
    }
    
    params = {
        "token": API_KEY,
        "query": json.dumps(query_data) # Must be a JSON string
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        data = response.json()
        
        if response.status_code == 200 and "data" in data:
            kline_list = data["data"].get("kline_list", [])
            if not kline_list:
                print("❌ No data returned for this symbol.")
                return

            df = pd.DataFrame(kline_list)
            
            # iTick/AllTick mapping: t=time, o=open, h=high, l=low, c=close, v=vol
            df.rename(columns={
                't': 'time',
                'o': 'open', 
                'h': 'high', 
                'l': 'low', 
                'c': 'close', 
                'v': 'tick_volume'
            }, inplace=True)
            
            df.to_csv(f"{symbol}_M1_historical.csv", index=False)
            print(f"✅ Successfully saved {len(df)} candles to {symbol}_M1_historical.csv")
        else:
            print(f"❌ API Error: {data}")
            
    except Exception as e:
        print(f"❌ Connection Error: {e}")

if __name__ == "__main__":
    get_bulk_historical("EURUSD")