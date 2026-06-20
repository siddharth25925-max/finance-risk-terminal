"""
risk.py
-------
Three methods to estimate portfolio risk from a returns series:

1. Historical VaR / CVaR
   Uses actual past returns — no assumptions about distribution.
   Simple and transparent.

2. Parametric VaR / CVaR  (also called Variance-Covariance)
   Assumes returns are normally distributed.
   Fast to compute; less accurate when returns have fat tails.

3. Monte Carlo VaR / CVaR
   Simulates thousands of future paths using estimated drift and volatility.
   Most flexible; can incorporate non-normal assumptions.

Terminology
-----------
confidence  = 0.95 means "we are 95% confident the loss won't exceed VaR"
VaR         = the loss threshold at the given confidence level
CVaR        = average loss in the worst (1 - confidence) % of scenarios
"""

import numpy as np
import scipy.stats as stats
from dataclasses import dataclass


@dataclass
class RiskMetrics:
    method:        str
    confidence:    float
    var_pct:       float   # VaR as a percentage of portfolio value
    cvar_pct:      float   # CVaR as a percentage of portfolio value
    var_dollar:    float   # VaR in dollar terms (for a given portfolio value)
    cvar_dollar:   float   # CVaR in dollar terms


def historical_var_cvar(
    returns: np.ndarray,
    confidence: float = 0.95,
    portfolio_value: float = 100_000
) -> RiskMetrics:
    """
    Historical simulation: sort past returns, cut off at the (1-confidence) tail.

    Example: with confidence=0.95, we look at the worst 5% of days.
    VaR  = the return at the 5th percentile (the boundary of the worst 5%).
    CVaR = the mean of all returns worse than VaR.
    """
    # (1 - confidence) percentile of the loss distribution
    var_pct  = float(np.percentile(returns, (1 - confidence) * 100))

    # CVaR = mean of returns that are worse (more negative) than VaR
    tail_returns = returns[returns <= var_pct]
    cvar_pct     = float(tail_returns.mean()) if len(tail_returns) > 0 else var_pct

    return RiskMetrics(
        method        = "Historical",
        confidence    = confidence,
        var_pct       = var_pct,
        cvar_pct      = cvar_pct,
        var_dollar    = abs(var_pct)  * portfolio_value,
        cvar_dollar   = abs(cvar_pct) * portfolio_value,
    )


def parametric_var_cvar(
    returns: np.ndarray,
    confidence: float = 0.95,
    portfolio_value: float = 100_000
) -> RiskMetrics:
    """
    Parametric (normal distribution) method.
    Fits a Gaussian to the returns and uses the inverse CDF for VaR.
    """
    mu    = returns.mean()
    sigma = returns.std()

    # z-score for the given confidence level (e.g. 1.645 for 95%)
    z      = stats.norm.ppf(1 - confidence)
    var_pct = mu + z * sigma

    # CVaR under normality has a closed-form formula
    phi     = stats.norm.pdf(z)         # PDF of standard normal at z
    cvar_pct = mu - sigma * phi / (1 - confidence)

    return RiskMetrics(
        method        = "Parametric",
        confidence    = confidence,
        var_pct       = var_pct,
        cvar_pct      = cvar_pct,
        var_dollar    = abs(var_pct)  * portfolio_value,
        cvar_dollar   = abs(cvar_pct) * portfolio_value,
    )


def monte_carlo_var_cvar(
    returns: np.ndarray,
    confidence: float  = 0.95,
    portfolio_value: float = 100_000,
    n_simulations: int = 10_000,
    horizon_days: int  = 1,
    random_state: int  = 42
) -> RiskMetrics:
    """
    Monte Carlo simulation.
    Draws `n_simulations` random return scenarios using the historical
    mean and std of returns, then applies VaR / CVaR on the simulated outcomes.

    horizon_days = 1 for daily VaR, 10 for 10-day (Basel requirement).
    """
    rng   = np.random.default_rng(random_state)
    mu    = returns.mean()
    sigma = returns.std()

    # Simulate `n_simulations` paths over `horizon_days`
    # For horizon > 1, sum multiple daily draws
    sim_returns = rng.normal(
        loc   = mu    * horizon_days,
        scale = sigma * np.sqrt(horizon_days),
        size  = n_simulations
    )

    var_pct  = float(np.percentile(sim_returns, (1 - confidence) * 100))
    tail     = sim_returns[sim_returns <= var_pct]
    cvar_pct = float(tail.mean()) if len(tail) > 0 else var_pct

    return RiskMetrics(
        method        = f"Monte Carlo ({n_simulations:,} sims)",
        confidence    = confidence,
        var_pct       = var_pct,
        cvar_pct      = cvar_pct,
        var_dollar    = abs(var_pct)  * portfolio_value,
        cvar_dollar   = abs(cvar_pct) * portfolio_value,
    )


def print_risk_summary(metrics_list: list[RiskMetrics]):
    """Pretty-print a comparison table of all three methods."""
    print("\n" + "=" * 62)
    print(f"{'Method':<28}  {'VaR %':>8}  {'CVaR %':>8}  {'VaR $':>10}")
    print("-" * 62)
    for m in metrics_list:
        print(f"{m.method:<28}  {m.var_pct:>7.3%}  {m.cvar_pct:>7.3%}  ${m.var_dollar:>9,.0f}")
    print("=" * 62)
    print(f"Confidence level: {metrics_list[0].confidence:.0%}")
    print()


if __name__ == "__main__":
    # Generate fake return data for a quick test
    rng     = np.random.default_rng(0)
    returns = rng.normal(-0.0002, 0.012, 500)   # ~500 days of returns

    hist   = historical_var_cvar(returns)
    param  = parametric_var_cvar(returns)
    mc     = monte_carlo_var_cvar(returns)

    print_risk_summary([hist, param, mc])
