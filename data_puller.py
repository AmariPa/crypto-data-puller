import os
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.common.exceptions import APIError


# Load API Keys
load_dotenv()
ALPACA_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_SECRET = os.getenv("ALPACA_API_SECRET")

if ALPACA_KEY and ALPACA_SECRET:
    client = CryptoHistoricalDataClient(ALPACA_KEY, ALPACA_SECRET)
else:
    client = CryptoHistoricalDataClient()


# Parameters
symbol = "BTC/USD"        
start_date = "2025-06-01"
end_date = "2025-08-30"
resample_tf = "1min"        


def main():
    request_params = CryptoBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame.Minute,
        start=start_date,
        end=end_date
    )

    print(f"Fetching {symbol} 1-min bars from {start_date} to {end_date}...")

    try:
        bars = client.get_crypto_bars(request_params).df
    except APIError as e:
        print("\n[Alpaca APIError]")
        print(e)
        return
    except Exception as e:
        print("\n[Unexpected error]")
        print(e)
        return

    if bars is None or len(bars) == 0:
        print("No data returned from Alpaca.")
        return

    if isinstance(bars.index, pd.MultiIndex):
        try:
            df = bars.xs(symbol, level=0).copy()
        except KeyError:
            print(f"Symbol {symbol} not found in returned data index.")
            return
    else:
        df = bars.copy()

    df.index = pd.to_datetime(df.index, utc=True).tz_convert("America/New_York")
    df_resampled = df.resample(resample_tf).agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum"
    }).dropna()
    
    safe_symbol = symbol.replace("/", "")
    fname = f"{safe_symbol}_{resample_tf}_{start_date}_{end_date}.csv"

    df_resampled.to_csv(fname)

    print(f"\nSaved {len(df_resampled)} bars → {fname}")
    print("\nPreview:")
    print(df_resampled.head(10))


if __name__ == "__main__":
    main()
