"""
dashboard.py
------------
A professional, Bloomberg-terminal-style dashboard with:
  - Dark theme throughout
  - Company logos fetched automatically
  - Candlestick price charts (OHLC)
  - RSI gauge with color zones
  - Buy/Sell/Hold signals with reasoning
  - VaR/CVaR risk metrics

Run with:
    streamlit run dashboard.py
"""

import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

from data_loader   import download_stock_data, get_fast_quote
from features      import engineer_features
from risk          import historical_var_cvar
from signals        import generate_signal
from company_info   import get_company_info, search_companies


# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="Terminal | Risk & Signals", layout="wide", page_icon="◆")


# ── DARK THEME — Bloomberg terminal style ───────────────────────────────────────
DARK_CSS = """
<style>
    .stApp { background-color: #0a0e14; }

    section[data-testid="stSidebar"] {
        background-color: #0d1117;
        border-right: 1px solid #1f2733;
    }
    section[data-testid="stSidebar"] * { color: #c9d1d9 !important; }

    h1, h2, h3 { color: #e8edf3 !important; font-weight: 500 !important; }

    .stApp, .stApp p, .stApp span, .stApp label { color: #c9d1d9; }
    .stCaption, [data-testid="stCaptionContainer"] { color: #6b7785 !important; }

    [data-testid="stMetric"] {
        background-color: #131820;
        border: 1px solid #1f2733;
        border-radius: 10px;
        padding: 14px 16px;
    }
    [data-testid="stMetricLabel"] { color: #6b7785 !important; font-size: 12px !important; }
    [data-testid="stMetricValue"] { color: #e8edf3 !important; font-weight: 500 !important; }

    .stTabs [data-baseweb="tab-list"] { background-color: transparent; gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #131820; border-radius: 8px 8px 0 0;
        color: #6b7785; padding: 10px 18px; border: 1px solid #1f2733;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1a2230 !important; color: #e8edf3 !important;
        border-bottom: 2px solid #4ade80 !important;
    }

    [data-testid="stExpander"] {
        background-color: #131820; border: 1px solid #1f2733; border-radius: 8px;
    }

    [data-testid="stDataFrame"] { border: 1px solid #1f2733; border-radius: 8px; }

    .stTextArea textarea, .stNumberInput input, .stTextInput input {
        background-color: #131820 !important; color: #e8edf3 !important;
        border: 1px solid #1f2733 !important;
    }

    [data-baseweb="select"] > div {
        background-color: #131820 !important; border: 1px solid #1f2733 !important;
        color: #e8edf3 !important;
    }
    [data-baseweb="popover"] [data-baseweb="menu"] {
        background-color: #131820 !important; border: 1px solid #1f2733 !important;
    }
    [data-baseweb="popover"] li {
        background-color: #131820 !important; color: #c9d1d9 !important;
        font-size: 13px !important;
    }
    [data-baseweb="popover"] li:hover {
        background-color: #1a2230 !important;
    }
    [data-baseweb="select"] svg { fill: #6b7785 !important; }

    .stButton button {
        background-color: #1a2230; color: #e8edf3; border: 1px solid #2a3441;
        border-radius: 8px;
    }
    .stButton button:hover { background-color: #232d3d; border-color: #3a4654; }

    .ticker-header {
        display: flex; align-items: center; gap: 14px;
        background-color: #131820; border: 1px solid #1f2733;
        border-radius: 10px; padding: 16px 20px; margin-bottom: 16px;
    }
    .ticker-logo {
        width: 44px; height: 44px; border-radius: 8px;
        background: white; padding: 6px; object-fit: contain;
    }
    .ticker-logo-fallback {
        width: 44px; height: 44px; border-radius: 8px;
        color: #ffffff; font-weight: 500; font-size: 18px;
        display: flex; align-items: center; justify-content: center;
    }
    .ticker-name { color: #e8edf3; font-size: 17px; font-weight: 500; margin: 0; }
    .ticker-sub  { color: #6b7785; font-size: 13px; margin: 0; }
    .ticker-price { font-size: 24px; font-weight: 500; margin: 0; }
    .price-up   { color: #4ade80; }
    .price-down { color: #f87171; }

    .signal-badge {
        display: inline-block; padding: 4px 14px; border-radius: 6px;
        font-size: 13px; font-weight: 500;
    }
    .signal-buy  { background-color: rgba(74, 222, 128, 0.15); color: #4ade80; }
    .signal-sell { background-color: rgba(248, 113, 113, 0.15); color: #f87171; }
    .signal-hold { background-color: rgba(250, 204, 21, 0.15); color: #facc15; }

    @keyframes pulse-dot {
        0%   { box-shadow: 0 0 0 0 rgba(74, 222, 128, 0.6); }
        70%  { box-shadow: 0 0 0 8px rgba(74, 222, 128, 0); }
        100% { box-shadow: 0 0 0 0 rgba(74, 222, 128, 0); }
    }
    @keyframes pulse-dot-red {
        0%   { box-shadow: 0 0 0 0 rgba(248, 113, 113, 0.6); }
        70%  { box-shadow: 0 0 0 8px rgba(248, 113, 113, 0); }
        100% { box-shadow: 0 0 0 0 rgba(248, 113, 113, 0); }
    }
    .live-dot {
        display: inline-block; width: 9px; height: 9px; border-radius: 50%;
        margin-right: 8px; vertical-align: middle;
        animation: pulse-dot 1.6s infinite;
    }
    .live-dot.down { animation-name: pulse-dot-red; }
    .live-label {
        font-size: 12px; color: #6b7785; letter-spacing: 0.5px;
        text-transform: uppercase; vertical-align: middle;
    }
</style>
"""
st.markdown(DARK_CSS, unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="display:flex; align-items:center; gap:10px; margin-bottom:2px;">
        <div style="width:10px; height:10px; border-radius:2px; background:#4ade80;"></div>
        <h1 style="margin:0; letter-spacing:0.3px;">RISK &amp; SIGNAL TERMINAL</h1>
    </div>
    <p style="color:#6b7785; margin-top:6px; font-size:13px; letter-spacing:0.3px;">
        LIVE PRICES&nbsp;&nbsp;·&nbsp;&nbsp;BUY/SELL SIGNALS&nbsp;&nbsp;·&nbsp;&nbsp;VAR/CVAR RISK METRICS
    </p>
    """,
    unsafe_allow_html=True
)


# ── Sidebar ──────────────────────────────────────────────────────────────────
st.sidebar.header("SETTINGS")

# ── Watchlist persisted in session state ───────────────────────────────────────
if "watchlist" not in st.session_state:
    st.session_state.watchlist = ["AAPL", "MSFT", "GOOGL", "RELIANCE.NS", "TCS.NS"]

st.sidebar.markdown("**Search & add a stock**")
search_query = st.sidebar.text_input(
    "Type a ticker or company name",
    value="",
    placeholder="e.g. apple, TSLA, infosys ...",
    key="stock_search_box",
    label_visibility="collapsed",
)

selected_ticker = None

if search_query.strip():
    matches = search_companies(search_query, max_results=8)

    if not matches:
        raw = search_query.strip().upper()
        # Only treat the raw text as a literal ticker guess if it LOOKS like one:
        # letters/numbers/dots/hyphens only, no spaces, reasonably short.
        looks_like_ticker = (
            1 <= len(raw) <= 12
            and " " not in raw
            and all(c.isalnum() or c in ".-" for c in raw)
        )
        if looks_like_ticker:
            matches = [{"ticker": raw, "name": "(unverified — typed directly)"}]
        else:
            st.sidebar.caption(
                f'No match found for "{search_query.strip()}". '
                "Try the exact ticker symbol (e.g. AAPL, RELIANCE.NS) instead of a company name phrase."
            )

    # Build dropdown option labels with ticker, name, AND a fast live price all in one row
    option_labels = ["Select a match..."]
    label_to_ticker = {}

    for m in matches:
        try:
            q = get_fast_quote(m["ticker"])
            price_str = f"${q['price']:,.2f} ({q['pct_change']:+.2%})"
        except Exception:
            price_str = "price n/a"

        label = f"{m['ticker']}  ·  {m['name']}  ·  {price_str}"
        option_labels.append(label)
        label_to_ticker[label] = m["ticker"]

    chosen_label = st.sidebar.selectbox(
        "Matching results",
        options=option_labels,
        key="search_dropdown",
        label_visibility="collapsed",
    )

    if chosen_label != "Select a match...":
        selected_ticker = label_to_ticker[chosen_label]
        already_added = selected_ticker in st.session_state.watchlist

        if already_added:
            st.sidebar.button("Already in watchlist", disabled=True, key="already_in_wl")
        else:
            if st.sidebar.button(f"+ Add {selected_ticker} to watchlist", key="confirm_add_btn"):
                # Validate the ticker actually returns real data before committing it —
                # catches renamed/delisted/demerged tickers (e.g. corporate actions)
                # that exist in our curated list but no longer trade under that symbol.
                with st.sidebar.status(f"Verifying {selected_ticker} ...", expanded=False) as status:
                    try:
                        get_fast_quote(selected_ticker)
                        status.update(label=f"{selected_ticker} verified", state="complete")
                        st.session_state.watchlist.append(selected_ticker)
                        st.rerun()
                    except Exception:
                        status.update(label=f"{selected_ticker} has no data on Yahoo Finance", state="error")
                        st.sidebar.caption(
                            f'"{selected_ticker}" could not be verified — it may have been '
                            "renamed, delisted, or restructured. Try searching the company's "
                            "current name to find its new ticker."
                        )

st.sidebar.markdown("---")
st.sidebar.markdown("**Your watchlist**")

for t in list(st.session_state.watchlist):
    wcol1, wcol2 = st.sidebar.columns([4, 1])
    wcol1.markdown(f"<span style='font-size:13px;'>{t}</span>", unsafe_allow_html=True)
    if wcol2.button("✕", key=f"remove_{t}", help=f"Remove {t}"):
        st.session_state.watchlist.remove(t)
        st.rerun()

tickers = st.session_state.watchlist

st.sidebar.markdown("---")
portfolio_value = st.sidebar.number_input("Portfolio value ($)", value=100_000, step=10_000)
confidence       = st.sidebar.select_slider("Confidence level", options=[0.90, 0.95, 0.99], value=0.95)
auto_refresh     = st.sidebar.checkbox("Auto-refresh every 60s", value=False)

if st.sidebar.button("REFRESH NOW"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
st.sidebar.caption("Educational tool. Not financial advice.")



# ── Cached data loading ────────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def load_ticker_data(ticker: str):
    df   = download_stock_data(ticker, "2023-01-01", datetime.now().strftime("%Y-%m-%d"))
    feat = engineer_features(df)
    return feat


def get_scalar(series_like, idx):
    """Safely extract a single float, regardless of column shape."""
    col = series_like
    if hasattr(col, "ndim") and col.ndim > 1:
        col = col.iloc[:, 0]
    return float(col.iloc[idx])


def flatten(col):
    """Flatten a possibly multi-dimensional column to a 1D series."""
    if hasattr(col, "ndim") and col.ndim > 1:
        return col.iloc[:, 0]
    return col


def render_ticker_header(ticker, info, price, pct_change, signal):
    badge_colors = ["#534AB7", "#0F6E56", "#993C1D", "#993556", "#185FA5", "#3B6D11", "#854F0B", "#A32D2D"]
    color_idx = sum(ord(c) for c in info["name"]) % len(badge_colors)
    badge_bg = badge_colors[color_idx]

    logo_html = (
        f'<img src="{info["logo_url"]}" class="ticker-logo" '
        f'onerror="this.onerror=null;this.outerHTML=\'<div class=ticker-logo-fallback style=background:{badge_bg}>{info["initial"]}</div>\'" />'
        if info["logo_url"] else
        f'<div class="ticker-logo-fallback" style="background:{badge_bg};">{info["initial"]}</div>'
    )
    price_class = "price-up" if pct_change >= 0 else "price-down"
    arrow       = "▲" if pct_change >= 0 else "▼"
    signal_class = {"BUY": "signal-buy", "SELL": "signal-sell", "HOLD": "signal-hold"}.get(signal.recommendation, "signal-hold")

    st.markdown(f"""
    <div class="ticker-header">
        {logo_html}
        <div style="flex: 1;">
            <p class="ticker-name">{ticker}</p>
            <p class="ticker-sub">{info["name"]}</p>
        </div>
        <div style="text-align: right;">
            <p class="ticker-price {price_class}"><span class="live-dot {'' if pct_change >= 0 else 'down'}" style="background-color:{'#4ade80' if pct_change >= 0 else '#f87171'};"></span>${price:,.2f}</p>
            <p class="{price_class}" style="margin:0; font-size:13px;">{arrow} {pct_change:+.2%} <span class="live-label">live</span></p>
        </div>
        <div class="signal-badge {signal_class}">{signal.recommendation} · {signal.confidence}</div>
    </div>
    """, unsafe_allow_html=True)


def make_candlestick_chart(feat, ticker):
    """Professional dark-themed candlestick chart with a pulsing live-price marker."""
    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=feat.index,
        open=flatten(feat["Open"]),
        high=flatten(feat["High"]),
        low=flatten(feat["Low"]),
        close=flatten(feat["Close"]),
        name="Price",
        increasing_line_color="#4ade80", increasing_fillcolor="#4ade80",
        decreasing_line_color="#f87171", decreasing_fillcolor="#f87171",
    ))

    fig.add_trace(go.Scatter(
        x=feat.index, y=feat["ma_20"], name="MA 20",
        line=dict(color="#60a5fa", width=1.3, dash="dot")
    ))
    fig.add_trace(go.Scatter(
        x=feat.index, y=feat["ma_50"], name="MA 50",
        line=dict(color="#facc15", width=1.3, dash="dot")
    ))

    # Live price marker at the most recent close
    last_x = feat.index[-1]
    last_y = float(flatten(feat["Close"]).iloc[-1])
    is_up  = last_y >= float(flatten(feat["Open"]).iloc[-1])
    dot_color = "#4ade80" if is_up else "#f87171"

    # Trace index 3: pulsing halo (animated via frames below)
    fig.add_trace(go.Scatter(
        x=[last_x], y=[last_y], mode="markers", name="Live",
        marker=dict(size=16, color=dot_color, opacity=0.25, line=dict(width=0)),
        showlegend=False, hoverinfo="skip",
    ))
    # Trace index 4: solid center dot, stays fixed
    fig.add_trace(go.Scatter(
        x=[last_x], y=[last_y], mode="markers", name="Live price",
        marker=dict(size=8, color=dot_color, line=dict(width=2, color="#0d1117")),
        showlegend=False,
        hovertemplate=f"Live: ${last_y:,.2f}<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text=f"{ticker} — OHLC Candlestick", font=dict(color="#e8edf3", size=15)),
        height=440,
        margin=dict(l=10, r=10, t=45, b=10),
        plot_bgcolor="#0d1117",
        paper_bgcolor="#0d1117",
        font=dict(color="#c9d1d9"),
        xaxis=dict(gridcolor="#1f2733", rangeslider_visible=False),
        yaxis=dict(gridcolor="#1f2733"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(color="#c9d1d9")),
        hovermode="x unified",
    )

    # Pulsing-ring animation frames for the outer halo marker (trace index 3)
    frames = []
    n_frames = 12
    for f_idx in range(n_frames):
        t = f_idx / (n_frames - 1)
        size    = 16 + 14 * t
        opacity = 0.30 * (1 - t)
        frames.append(go.Frame(
            data=[go.Scatter(marker=dict(size=size, opacity=opacity, color=dot_color))],
            traces=[3],
            name=str(f_idx),
        ))
    fig.frames = frames

    fig.update_layout(
        updatemenus=[dict(
            type="buttons", showactive=False, visible=False,
            buttons=[dict(
                label="Play", method="animate",
                args=[None, dict(
                    frame=dict(duration=130, redraw=True),
                    fromcurrent=True, mode="immediate",
                    transition=dict(duration=0),
                )]
            )]
        )]
    )

    return fig, dot_color


def make_rsi_chart(feat, ticker):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=feat.index, y=feat["rsi_14"], name="RSI",
        line=dict(color="#a78bfa", width=1.6),
        fill="tozeroy", fillcolor="rgba(167, 139, 250, 0.08)"
    ))
    fig.add_hrect(y0=70, y1=100, fillcolor="rgba(248, 113, 113, 0.08)", line_width=0)
    fig.add_hrect(y0=0,  y1=30,  fillcolor="rgba(74, 222, 128, 0.08)", line_width=0)
    fig.add_hline(y=70, line_dash="dot", line_color="#f87171", annotation_text="Overbought", annotation_font_color="#f87171")
    fig.add_hline(y=30, line_dash="dot", line_color="#4ade80", annotation_text="Oversold",   annotation_font_color="#4ade80")

    fig.update_layout(
        title=dict(text=f"{ticker} — RSI (14-day)", font=dict(color="#e8edf3", size=14)),
        height=220,
        margin=dict(l=10, r=10, t=40, b=10),
        plot_bgcolor="#0d1117",
        paper_bgcolor="#0d1117",
        font=dict(color="#c9d1d9"),
        xaxis=dict(gridcolor="#1f2733"),
        yaxis=dict(gridcolor="#1f2733", range=[0, 100]),
        showlegend=False,
    )
    return fig


# ── Main render loop ────────────────────────────────────────────────────────────
if not tickers:
    st.warning("Add at least one ticker in the sidebar to get started.")
    st.stop()

tabs = st.tabs([f"  {t}  " for t in tickers] + ["  COMPARE ALL  "])
summary_rows = []

for i, ticker in enumerate(tickers):
    with tabs[i]:
        try:
            with st.spinner(f"Loading {ticker} ..."):
                feat = load_ticker_data(ticker)
        except Exception as e:
            st.error(
                f"Could not load {ticker}: this ticker may have been renamed, "
                f"delisted, or restructured by the company (e.g. a demerger or "
                f"corporate action). Original error: {e}"
            )
            if st.button(f"Remove {ticker} from watchlist", key=f"remove_failed_{ticker}"):
                st.session_state.watchlist.remove(ticker)
                st.rerun()
            continue

        info  = get_company_info(ticker)
        price = get_scalar(feat["Close"], -1)
        prev  = get_scalar(feat["Close"], -2)
        pct_change = (price - prev) / prev

        signal  = generate_signal(feat, ticker)
        returns = feat["log_return"].values
        risk    = historical_var_cvar(returns, confidence, portfolio_value)

        render_ticker_header(ticker, info, price, pct_change, signal)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("RSI (14d)", f"{signal.rsi:.1f}")
        col2.metric("Signal score", f"{signal.score:+d}", help="Range: -5 (strong sell) to +5 (strong buy)")
        col3.metric(f"VaR ({confidence:.0%})", f"{risk.var_pct:.2%}", f"${risk.var_dollar:,.0f}")
        col4.metric(f"CVaR ({confidence:.0%})", f"{risk.cvar_pct:.2%}", f"${risk.cvar_dollar:,.0f}")

        with st.expander(f"Why {signal.recommendation}?", expanded=True):
            for reason in signal.reasons:
                st.markdown(f"<span style='color:#c9d1d9'>•&nbsp; {reason}</span>", unsafe_allow_html=True)

        candle_fig, _dot_color = make_candlestick_chart(feat, ticker)
        candle_html = candle_fig.to_html(
            include_plotlyjs="cdn", full_html=False,
            config={"displaylogo": False, "responsive": True},
            div_id=f"candle_{ticker.replace('.', '_')}",
            post_script=(
                f"var gd = document.getElementById('candle_{ticker.replace('.', '_')}');"
                "Plotly.animate(gd, null, {frame:{duration:130,redraw:true},transition:{duration:0},"
                "fromcurrent:true,mode:'immediate'});"
            ),
        )
        st.components.v1.html(candle_html, height=460, scrolling=False)
        st.plotly_chart(make_rsi_chart(feat, ticker), use_container_width=True)

        summary_rows.append({
            "Ticker": ticker, "Company": info["name"],
            "Price": f"${price:,.2f}", "Change": f"{pct_change:+.2%}",
            "Signal": signal.recommendation, "Confidence": signal.confidence,
            "RSI": f"{signal.rsi:.1f}", "VaR": f"{risk.var_pct:.2%}", "CVaR": f"{risk.cvar_pct:.2%}",
        })


with tabs[-1]:
    st.subheader("WATCHLIST SUMMARY")
    if summary_rows:
        summary_df = pd.DataFrame(summary_rows)

        def highlight_signal(val):
            if val == "BUY":  return "background-color: rgba(74,222,128,0.15); color: #4ade80"
            if val == "SELL": return "background-color: rgba(248,113,113,0.15); color: #f87171"
            if val == "HOLD": return "background-color: rgba(250,204,21,0.15); color: #facc15"
            return ""

        styled = summary_df.style.map(highlight_signal, subset=["Signal"])
        st.dataframe(styled, use_container_width=True, hide_index=True)
    else:
        st.info("No data loaded yet.")

    st.markdown("---")
    st.caption("Disclaimer: educational tool using simple technical indicators. Not financial advice.")


if auto_refresh:
    time.sleep(60)
    st.cache_data.clear()
    st.rerun()
