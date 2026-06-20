"""
features.py
-----------
Turns raw OHLCV price data into ML-ready features.

Features created
----------------
- daily_return     : percentage change in closing price each day
- log_return       : natural-log return (better statistical properties)
- volatility_20d   : rolling 20-day standard deviation of daily returns
- ma_20 / ma_50    : 20-day and 50-day moving averages of Close
- rsi_14           : Relative Strength Index (momentum indicator, 0-100)
- high_low_range   : (High - Low) / Close — measures intraday volatility
"""

import numpy as np
import pandas as pd


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add technical and statistical features to the price DataFrame.

    Parameters
    ----------
    df : pd.DataFrame  Must contain columns: Open, High, Low, Close, Volume

    Returns
    -------
    pd.DataFrame with all original columns plus new feature columns.
    NaN rows (from rolling windows) are dropped.
    """
    out = df.copy()

    # --- Returns ---
    out["daily_return"] = out["Close"].pct_change()                    # e.g. +0.012 = +1.2%
    out["log_return"]   = np.log(out["Close"] / out["Close"].shift(1)) # log-scale return

    # --- Volatility (rolling std of daily returns over 20 trading days) ---
    out["volatility_20d"] = out["daily_return"].rolling(window=20).std()

    # --- Moving averages ---
    out["ma_20"] = out["Close"].rolling(window=20).mean()
    out["ma_50"] = out["Close"].rolling(window=50).mean()

    # --- RSI (Relative Strength Index) ---
    out["rsi_14"] = _compute_rsi(out["Close"], period=14)

    # --- Intraday range ---
    out["high_low_range"] = (out["High"] - out["Low"]) / out["Close"]

    # Drop rows with NaN (result of rolling windows at start of series)
    out.dropna(inplace=True)

    print(f"[features] Feature engineering done. Shape: {out.shape}")
    return out


def _compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """
    Compute RSI using Wilder's smoothed moving average method.
    RSI > 70 = potentially overbought; RSI < 30 = potentially oversold.
    """
    delta = series.diff()
    gain  = delta.clip(lower=0)
    loss  = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()

    rs  = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


if __name__ == "__main__":
    from data_loader import download_stock_data

    df  = download_stock_data("AAPL", "2022-01-01", "2024-01-01")
    out = engineer_features(df)
    print(out[["Close", "daily_return", "volatility_20d", "rsi_14"]].tail(10))
