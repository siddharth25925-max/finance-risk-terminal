"""
visualize.py
------------
Creates four charts saved to an 'outputs/' folder:
  1. return_distribution.png  — histogram of returns with VaR / CVaR lines
  2. price_history.png        — closing price with 20-day / 50-day MA
  3. training_loss.png        — LSTM training vs validation loss over epochs
  4. risk_comparison.png      — bar chart comparing VaR across three methods
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

OUTPUT_DIR = "outputs"


def _ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def plot_return_distribution(returns: np.ndarray, hist_var: float, hist_cvar: float,
                              ticker: str = "Stock"):
    """Histogram of daily returns with VaR and CVaR marked."""
    _ensure_output_dir()
    fig, ax = plt.subplots(figsize=(10, 5))

    sns.histplot(returns, bins=60, kde=True, ax=ax,
                 color="#4C72B0", edgecolor="white", linewidth=0.4, alpha=0.7)

    ax.axvline(hist_var,  color="#E74C3C", linewidth=1.8, linestyle="--", label=f"VaR  95% = {hist_var:.3%}")
    ax.axvline(hist_cvar, color="#C0392B", linewidth=1.8, linestyle=":",  label=f"CVaR 95% = {hist_cvar:.3%}")

    # Shade the tail
    ax.fill_betweenx([0, ax.get_ylim()[1] if ax.get_ylim()[1] else 100],
                     returns.min(), hist_var,
                     alpha=0.12, color="#E74C3C")

    ax.set_title(f"{ticker} — Daily Return Distribution with VaR & CVaR", fontsize=13)
    ax.set_xlabel("Daily log-return")
    ax.set_ylabel("Frequency")
    ax.legend(framealpha=0.9)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, "return_distribution.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"[viz] Saved: {path}")


def plot_price_history(df: pd.DataFrame, ticker: str = "Stock"):
    """Closing price with moving averages."""
    _ensure_output_dir()
    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(df.index, df["Close"], color="#2C3E50", linewidth=1,   label="Close price")
    ax.plot(df.index, df["ma_20"], color="#3498DB", linewidth=1.2, linestyle="--", label="20-day MA")
    ax.plot(df.index, df["ma_50"], color="#E67E22", linewidth=1.2, linestyle="--", label="50-day MA")

    ax.set_title(f"{ticker} — Price History", fontsize=13)
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.legend()
    ax.grid(True, alpha=0.3, linewidth=0.5)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, "price_history.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"[viz] Saved: {path}")


def plot_training_loss(history):
    """LSTM training vs validation loss over epochs."""
    _ensure_output_dir()
    fig, ax = plt.subplots(figsize=(8, 4))

    epochs = range(1, len(history.history["loss"]) + 1)
    ax.plot(epochs, history.history["loss"],     label="Training loss",   color="#3498DB")
    ax.plot(epochs, history.history["val_loss"], label="Validation loss", color="#E74C3C", linestyle="--")

    ax.set_title("LSTM Training History", fontsize=13)
    ax.set_xlabel("Epoch")
    ax.set_ylabel("MSE Loss")
    ax.legend()
    ax.grid(True, alpha=0.3, linewidth=0.5)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, "training_loss.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"[viz] Saved: {path}")


def plot_risk_comparison(metrics_list, ticker: str = "Stock"):
    """Grouped bar chart comparing VaR and CVaR across all three methods."""
    _ensure_output_dir()
    methods   = [m.method for m in metrics_list]
    var_vals  = [abs(m.var_pct)  * 100 for m in metrics_list]
    cvar_vals = [abs(m.cvar_pct) * 100 for m in metrics_list]

    x     = np.arange(len(methods))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5))
    bars1 = ax.bar(x - width/2, var_vals,  width, label="VaR",  color="#3498DB", alpha=0.85)
    bars2 = ax.bar(x + width/2, cvar_vals, width, label="CVaR", color="#E74C3C", alpha=0.85)

    ax.set_title(f"{ticker} — VaR & CVaR Comparison (95% confidence)", fontsize=13)
    ax.set_ylabel("Loss as % of portfolio")
    ax.set_xticks(x)
    ax.set_xticklabels(methods, fontsize=9)
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3, linewidth=0.5)

    # Add value labels on bars
    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f"{bar.get_height():.2f}%", ha="center", va="bottom", fontsize=8)
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f"{bar.get_height():.2f}%", ha="center", va="bottom", fontsize=8)

    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, "risk_comparison.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"[viz] Saved: {path}")
