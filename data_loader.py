"""
data_loader.py
--------------
Downloads historical stock price data using yfinance (Yahoo Finance).
No API key needed — it's free and open.
"""

import yfinance as yf
import pandas as pd


def download_stock_data(ticker: str, start: str, end: str) -> pd.DataFrame:
    """
    Download daily OHLCV data for a given stock ticker.

    Parameters
    ----------
    ticker : str   Stock symbol, e.g. "AAPL", "MSFT", "RELIANCE.NS"
    start  : str   Start date in "YYYY-MM-DD" format
    end    : str   End date   in "YYYY-MM-DD" format

    Returns
    -------
    pd.DataFrame with columns: Open, High, Low, Close, Volume
    """
    print(f"[data_loader] Downloading {ticker} from {start} to {end} ...")
    raw = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)

    if raw.empty:
        raise ValueError(f"No data returned for ticker '{ticker}'. Check the symbol and date range.")

    # Keep only the columns we need
    df = raw[["Open", "High", "Low", "Close", "Volume"]].copy()
    df.columns = ["Open", "High", "Low", "Close", "Volume"]  # flatten any multi-level columns
    df.dropna(inplace=True)

    print(f"[data_loader] Downloaded {len(df)} trading days.")
    return df


def get_fast_quote(ticker: str) -> dict:
    """
    Fetch ONLY the latest price + % change for a ticker — much faster than
    downloading full historical data. Used for instant search-result previews.

    Returns dict: {"price": float, "prev_close": float, "pct_change": float}
    Raises ValueError if the ticker is invalid or has no data.
    """
    t = yf.Ticker(ticker)

    # fast_info is yfinance's lightweight quote endpoint (no historical bars)
    try:
        fast = t.fast_info
        price = float(fast["lastPrice"])
        prev  = float(fast["previousClose"])
    except Exception:
        # Fallback: pull the last 2 days of daily bars if fast_info is unavailable
        hist = t.history(period="5d")
        if hist.empty or len(hist) < 2:
            raise ValueError(f"No quote data available for '{ticker}'.")
        price = float(hist["Close"].iloc[-1])
        prev  = float(hist["Close"].iloc[-2])

    pct_change = (price - prev) / prev if prev else 0.0

    return {"price": price, "prev_close": prev, "pct_change": pct_change}


if __name__ == "__main__":
    # Quick smoke-test: download Apple data for 2 years
    df = download_stock_data("AAPL", "2022-01-01", "2024-01-01")
    print(df.tail())

    quote = get_fast_quote("AAPL")
    print(f"Fast quote: {quote}")
