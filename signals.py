"""
signals.py
----------
Generates a Buy / Sell / Hold recommendation for a stock using three
combined signals:

1. Moving Average Crossover
   - 20-day MA crosses ABOVE 50-day MA  -> Bullish (Buy signal)
   - 20-day MA crosses BELOW 50-day MA  -> Bearish (Sell signal)

2. RSI (Relative Strength Index)
   - RSI < 30 -> Oversold (often a Buy opportunity)
   - RSI > 70 -> Overbought (often a Sell opportunity)

3. Recent momentum (5-day price trend)
   - Strong upward momentum supports a Buy
   - Strong downward momentum supports a Sell

Each signal casts a "vote". The combined recommendation is based on how
many signals agree. This is NOT financial advice — it's a rule-based
educational tool to help you understand technical analysis.
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass


@dataclass
class SignalResult:
    ticker:        str
    recommendation: str   # "BUY", "SELL", "HOLD"
    confidence:    str    # "Strong", "Moderate", "Weak"
    score:         int    # -3 to +3 (sum of votes)
    reasons:       list   # list of strings explaining why
    current_price: float
    rsi:           float
    ma_20:         float
    ma_50:         float


def generate_signal(df: pd.DataFrame, ticker: str = "Stock") -> SignalResult:
    """
    Analyze the most recent data and produce a Buy/Sell/Hold recommendation.

    Parameters
    ----------
    df : pd.DataFrame  Must contain Close, ma_20, ma_50, rsi_14 columns
                        (i.e. the output of features.engineer_features)
    """
    latest = df.iloc[-1]
    prev   = df.iloc[-2]

    price = float(latest["Close"])
    rsi   = float(latest["rsi_14"])
    ma20  = float(latest["ma_20"])
    ma50  = float(latest["ma_50"])

    score   = 0
    reasons = []

    # ── Signal 1: Moving Average Crossover ──────────────────────────────────
    ma20_prev = float(prev["ma_20"])
    ma50_prev = float(prev["ma_50"])

    if ma20 > ma50 and ma20_prev <= ma50_prev:
        score += 2
        reasons.append("Golden Cross: 20-day MA just crossed above 50-day MA (bullish)")
    elif ma20 < ma50 and ma20_prev >= ma50_prev:
        score -= 2
        reasons.append("Death Cross: 20-day MA just crossed below 50-day MA (bearish)")
    elif ma20 > ma50:
        score += 1
        reasons.append(f"Short-term trend is above long-term trend (MA20 ${ma20:.2f} > MA50 ${ma50:.2f})")
    else:
        score -= 1
        reasons.append(f"Short-term trend is below long-term trend (MA20 ${ma20:.2f} < MA50 ${ma50:.2f})")

    # ── Signal 2: RSI ─────────────────────────────────────────────────────────
    if rsi < 30:
        score += 2
        reasons.append(f"RSI is {rsi:.1f} — Oversold territory, potential bounce-back")
    elif rsi > 70:
        score -= 2
        reasons.append(f"RSI is {rsi:.1f} — Overbought territory, potential pullback")
    else:
        reasons.append(f"RSI is {rsi:.1f} — Neutral zone, no strong signal")

    # ── Signal 3: Recent momentum (5-day price change) ──────────────────────
    if len(df) >= 5:
        five_day_change = (price - float(df["Close"].iloc[-5])) / float(df["Close"].iloc[-5])
        if five_day_change > 0.03:
            score += 1
            reasons.append(f"Strong 5-day momentum: +{five_day_change:.1%}")
        elif five_day_change < -0.03:
            score -= 1
            reasons.append(f"Weak 5-day momentum: {five_day_change:.1%}")

    # ── Final recommendation ────────────────────────────────────────────────
    if score >= 3:
        recommendation, confidence = "BUY",  "Strong"
    elif score >= 1:
        recommendation, confidence = "BUY",  "Moderate"
    elif score <= -3:
        recommendation, confidence = "SELL", "Strong"
    elif score <= -1:
        recommendation, confidence = "SELL", "Moderate"
    else:
        recommendation, confidence = "HOLD", "Weak"

    return SignalResult(
        ticker          = ticker,
        recommendation  = recommendation,
        confidence      = confidence,
        score           = score,
        reasons         = reasons,
        current_price   = price,
        rsi             = rsi,
        ma_20           = ma20,
        ma_50           = ma50,
    )


def print_signal(result: SignalResult):
    """Pretty-print a signal result to the console."""
    print(f"\n{'='*55}")
    print(f"  {result.ticker}  —  ${result.current_price:.2f}")
    print(f"{'='*55}")
    print(f"  Recommendation: {result.recommendation}  ({result.confidence} confidence)")
    print(f"  Signal score:   {result.score:+d}  (range -5 to +5)")
    print(f"  Reasons:")
    for r in result.reasons:
        print(f"    - {r}")
    print(f"{'='*55}\n")
