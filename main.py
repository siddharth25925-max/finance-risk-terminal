import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
TICKER = "AAPL"
START_DATE = "2020-01-01"
END_DATE = "2024-12-31"
PORTFOLIO_VALUE = 100000
CONFIDENCE_LEVEL = 0.95
from data_loader import download_stock_data
from features import engineer_features
from model import train_model
from risk import historical_var_cvar, parametric_var_cvar, monte_carlo_var_cvar, print_risk_summary
from visualize import plot_return_distribution, plot_price_history, plot_training_loss, plot_risk_comparison
def main():
    df = download_stock_data(TICKER, START_DATE, END_DATE)
    feat_df = engineer_features(df)
    model, scaler, history, _ = train_model(feat_df)
    returns = feat_df["log_return"].values
    hist_risk = historical_var_cvar(returns, CONFIDENCE_LEVEL, PORTFOLIO_VALUE)
    param_risk = parametric_var_cvar(returns, CONFIDENCE_LEVEL, PORTFOLIO_VALUE)
    mc_risk = monte_carlo_var_cvar(returns, CONFIDENCE_LEVEL, PORTFOLIO_VALUE)
    print_risk_summary([hist_risk, param_risk, mc_risk])
    os.makedirs("outputs", exist_ok=True)
    plot_return_distribution(returns, hist_risk.var_pct, hist_risk.cvar_pct, TICKER)
    plot_price_history(feat_df, TICKER)
    plot_training_loss(history)
    plot_risk_comparison([hist_risk, param_risk, mc_risk], TICKER)
    print("[main] Done! Charts saved to outputs/ folder.")
if __name__ == "__main__":
    main()
