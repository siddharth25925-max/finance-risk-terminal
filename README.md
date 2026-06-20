# Finance Risk Model — VaR & CVaR with ML

A beginner-friendly Python project that downloads real stock data, trains an LSTM neural network, and calculates Value at Risk (VaR) and Conditional Value at Risk (CVaR) using three different methods.

---

## What you'll learn
- Downloading free financial data with `yfinance`
- Engineering financial features (returns, volatility, RSI, moving averages)
- Building and training an LSTM neural network with TensorFlow / Keras
- Computing VaR and CVaR via Historical, Parametric, and Monte Carlo methods
- Visualizing results with Matplotlib

---

## Project structure

```
finance_risk_model/
├── main.py               ← Run this file to execute everything
├── requirements.txt      ← Python packages to install
├── src/
│   ├── data_loader.py    ← Downloads stock data from Yahoo Finance
│   ├── features.py       ← Engineers ML features from prices
│   ├── model.py          ← Builds and trains the LSTM neural network
│   ├── risk.py           ← Computes VaR and CVaR (3 methods)
│   └── visualize.py      ← Creates and saves all charts
└── outputs/              ← Charts are saved here (created automatically)
```

---

## Setup (step by step)

### 1. Open the project in VS Code
```
File → Open Folder → select the finance_risk_model/ folder
```

### 2. Open a terminal in VS Code
```
Terminal → New Terminal   (or press Ctrl + ` )
```

### 3. Create a virtual environment (keeps packages isolated)
```bash
python -m venv venv
```

Activate it:
- **Windows:** `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

You should see `(venv)` appear at the start of the terminal prompt.

### 4. Install dependencies
```bash
pip install -r requirements.txt
```
This installs TensorFlow, yfinance, pandas, matplotlib, etc.
It may take 2–4 minutes.

### 5. Run the project
```bash
python main.py
```

---

## Customising the model

Open `main.py` and edit the SETTINGS block at the top:

```python
TICKER           = "AAPL"       # Change to any stock, e.g. "MSFT", "TCS.NS"
START_DATE       = "2020-01-01"
END_DATE         = "2024-12-31"
PORTFOLIO_VALUE  = 100_000      # Your portfolio size
CONFIDENCE_LEVEL = 0.95         # 95% or 0.99 for 99% confidence
```

### Indian stock examples
| Company   | Ticker      |
|-----------|-------------|
| Reliance  | RELIANCE.NS |
| TCS       | TCS.NS      |
| Infosys   | INFY.NS     |
| HDFC Bank | HDFCBANK.NS |

---

## Output charts

After running, check the `outputs/` folder for:

| File | What it shows |
|------|--------------|
| `return_distribution.png` | Histogram of daily returns with VaR & CVaR lines |
| `price_history.png`       | Closing price with 20-day and 50-day moving averages |
| `training_loss.png`       | LSTM training loss curve across epochs |
| `risk_comparison.png`     | Side-by-side VaR/CVaR comparison across all 3 methods |

---

## Understanding the output

```
Method                        VaR %     CVaR %      VaR $
Historical                  -1.842%   -2.901%    $1,842
Parametric                  -1.755%   -2.203%    $1,755
Monte Carlo (10,000 sims)   -1.820%   -2.280%    $1,820
Confidence level: 95%
```

- **VaR -1.84%** → On 95% of days, you won't lose more than 1.84% ($1,842 on a $100k portfolio)
- **CVaR -2.90%** → On the worst 5% of days, you'd lose on average 2.90%
- All three methods should give similar numbers — big differences suggest unusual return distributions

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'yfinance'`**
→ Make sure the virtual environment is activated and run `pip install -r requirements.txt` again.

**`No data returned for ticker`**
→ Check the ticker symbol. Yahoo Finance uses `.NS` suffix for NSE-listed Indian stocks.

**TensorFlow warnings about CUDA/GPU**
→ Ignore these — the model runs fine on CPU.
