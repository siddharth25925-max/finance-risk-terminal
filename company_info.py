"""
company_info.py
----------------
Maps stock tickers to company names and logo URLs.

Logos are fetched from Clearbit's free logo API (no API key needed):
  https://logo.clearbit.com/{domain}

We maintain a small lookup table mapping common tickers to their
company domain (needed for the logo API) and display name.
For unknown tickers, we fall back to a generated colored initial badge.
"""

TICKER_INFO = {
    # US Tech
    "AAPL":  {"name": "Apple Inc.",          "domain": "apple.com"},
    "MSFT":  {"name": "Microsoft Corp.",      "domain": "microsoft.com"},
    "GOOGL": {"name": "Alphabet Inc.",        "domain": "google.com"},
    "GOOG":  {"name": "Alphabet Inc.",        "domain": "google.com"},
    "AMZN":  {"name": "Amazon.com Inc.",      "domain": "amazon.com"},
    "META":  {"name": "Meta Platforms",       "domain": "meta.com"},
    "TSLA":  {"name": "Tesla Inc.",           "domain": "tesla.com"},
    "NVDA":  {"name": "NVIDIA Corp.",         "domain": "nvidia.com"},
    "NFLX":  {"name": "Netflix Inc.",         "domain": "netflix.com"},
    "AMD":   {"name": "Advanced Micro Devices","domain": "amd.com"},
    "INTC":  {"name": "Intel Corp.",          "domain": "intel.com"},
    "ORCL":  {"name": "Oracle Corp.",         "domain": "oracle.com"},
    "CRM":   {"name": "Salesforce Inc.",      "domain": "salesforce.com"},
    "ADBE":  {"name": "Adobe Inc.",           "domain": "adobe.com"},
    "PYPL":  {"name": "PayPal Holdings",      "domain": "paypal.com"},
    "UBER":  {"name": "Uber Technologies",    "domain": "uber.com"},
    "SNAP":  {"name": "Snap Inc.",            "domain": "snap.com"},
    "SHOP":  {"name": "Shopify Inc.",         "domain": "shopify.com"},
    "SPOT":  {"name": "Spotify Technology",   "domain": "spotify.com"},
    "ABNB":  {"name": "Airbnb Inc.",          "domain": "airbnb.com"},
    "SQ":    {"name": "Block Inc. (Square)",  "domain": "squareup.com"},
    "IBM":   {"name": "IBM Corp.",            "domain": "ibm.com"},
    "QCOM":  {"name": "Qualcomm Inc.",        "domain": "qualcomm.com"},
    "CSCO":  {"name": "Cisco Systems",        "domain": "cisco.com"},
    "TXN":   {"name": "Texas Instruments",    "domain": "ti.com"},
    "NOW":   {"name": "ServiceNow Inc.",      "domain": "servicenow.com"},
    "ZM":    {"name": "Zoom Video",           "domain": "zoom.us"},
    "PLTR":  {"name": "Palantir Technologies", "domain": "palantir.com"},

    # US Finance
    "JPM":   {"name": "JPMorgan Chase",       "domain": "jpmorganchase.com"},
    "BAC":   {"name": "Bank of America",      "domain": "bankofamerica.com"},
    "GS":    {"name": "Goldman Sachs",        "domain": "goldmansachs.com"},
    "V":     {"name": "Visa Inc.",            "domain": "visa.com"},
    "MA":    {"name": "Mastercard Inc.",      "domain": "mastercard.com"},
    "WFC":   {"name": "Wells Fargo",          "domain": "wellsfargo.com"},
    "MS":    {"name": "Morgan Stanley",       "domain": "morganstanley.com"},
    "AXP":   {"name": "American Express",     "domain": "americanexpress.com"},
    "BRK-B": {"name": "Berkshire Hathaway",   "domain": "berkshirehathaway.com"},

    # US Retail / Consumer
    "WMT":   {"name": "Walmart Inc.",         "domain": "walmart.com"},
    "COST":  {"name": "Costco Wholesale",     "domain": "costco.com"},
    "TGT":   {"name": "Target Corp.",         "domain": "target.com"},
    "NKE":   {"name": "Nike Inc.",            "domain": "nike.com"},
    "SBUX":  {"name": "Starbucks Corp.",      "domain": "starbucks.com"},
    "MCD":   {"name": "McDonald's Corp.",     "domain": "mcdonalds.com"},
    "KO":    {"name": "Coca-Cola Co.",        "domain": "coca-cola.com"},
    "PEP":   {"name": "PepsiCo Inc.",         "domain": "pepsico.com"},
    "DIS":   {"name": "Walt Disney Co.",      "domain": "disney.com"},

    # US Healthcare
    "JNJ":   {"name": "Johnson & Johnson",    "domain": "jnj.com"},
    "PFE":   {"name": "Pfizer Inc.",          "domain": "pfizer.com"},
    "UNH":   {"name": "UnitedHealth Group",   "domain": "unitedhealthgroup.com"},
    "ABBV":  {"name": "AbbVie Inc.",          "domain": "abbvie.com"},
    "LLY":   {"name": "Eli Lilly and Co.",    "domain": "lilly.com"},

    # Indian stocks (NSE)
    "RELIANCE.NS":  {"name": "Reliance Industries", "domain": "ril.com"},
    "TCS.NS":       {"name": "Tata Consultancy",    "domain": "tcs.com"},
    "INFY.NS":      {"name": "Infosys Ltd.",        "domain": "infosys.com"},
    "HDFCBANK.NS":  {"name": "HDFC Bank",           "domain": "hdfcbank.com"},
    "ICICIBANK.NS": {"name": "ICICI Bank",          "domain": "icicibank.com"},
    "SBIN.NS":      {"name": "State Bank of India", "domain": "sbi.co.in"},
    "WIPRO.NS":     {"name": "Wipro Ltd.",          "domain": "wipro.com"},
    "ITC.NS":       {"name": "ITC Ltd.",            "domain": "itcportal.com"},
    "BHARTIARTL.NS":{"name": "Bharti Airtel",       "domain": "airtel.in"},
    "ASIANPAINT.NS":{"name": "Asian Paints",        "domain": "asianpaints.com"},
    "MARUTI.NS":    {"name": "Maruti Suzuki",       "domain": "marutisuzuki.com"},
    "TMCV.NS":      {"name": "Tata Motors (Commercial Vehicles)", "domain": "cv.tatamotors.com"},
    "TMPV.NS":      {"name": "Tata Motors (Passenger Vehicles)",  "domain": "tatamotors.com"},
    "KOTAKBANK.NS": {"name": "Kotak Mahindra Bank", "domain": "kotak.com"},
    "AXISBANK.NS":  {"name": "Axis Bank",           "domain": "axisbank.com"},
    "HCLTECH.NS":   {"name": "HCL Technologies",    "domain": "hcltech.com"},
    "LT.NS":        {"name": "Larsen & Toubro",     "domain": "larsentoubro.com"},
    "SUNPHARMA.NS": {"name": "Sun Pharmaceutical",  "domain": "sunpharma.com"},
    "TITAN.NS":     {"name": "Titan Company",       "domain": "titan.co.in"},
    "BAJFINANCE.NS":{"name": "Bajaj Finance",       "domain": "bajajfinserv.in"},
    "ADANIENT.NS":  {"name": "Adani Enterprises",   "domain": "adani.com"},
    "ONGC.NS":      {"name": "Oil & Natural Gas Corp", "domain": "ongcindia.com"},
    "IOC.NS":       {"name": "Indian Oil Corporation", "domain": "iocl.com"},
    "BPCL.NS":      {"name": "Bharat Petroleum",     "domain": "bharatpetroleum.in"},
    "HINDPETRO.NS": {"name": "Hindustan Petroleum",  "domain": "hindustanpetroleum.com"},
    "NTPC.NS":      {"name": "NTPC Ltd.",           "domain": "ntpc.co.in"},
    "POWERGRID.NS": {"name": "Power Grid Corp.",    "domain": "powergrid.in"},
    "ULTRACEMCO.NS":{"name": "UltraTech Cement",    "domain": "ultratechcement.com"},
    "NESTLEIND.NS": {"name": "Nestle India",        "domain": "nestle.in"},
}


def get_company_info(ticker: str) -> dict:
    """
    Look up company name + logo URL for a ticker.
    Falls back to a generic entry for unknown tickers.
    """
    ticker = ticker.upper().strip()
    info = TICKER_INFO.get(ticker)

    if info:
        return {
            "name": info["name"],
            "logo_url": f"https://logos.hunter.io/{info['domain']}",
            "initial": info["name"][0],
        }

    # Unknown ticker: no logo, just use the ticker's first letter
    return {
        "name": ticker,
        "logo_url": None,
        "initial": ticker[0] if ticker else "?",
    }


def search_companies(query: str, max_results: int = 8) -> list:
    """
    Search the curated ticker list by ticker symbol OR company name.
    Used for autocomplete suggestions as the user types.

    Matching priority:
      1. Ticker starts with query (e.g. "AA" -> AAPL first)
      2. Company name starts with query (e.g. "App" -> Apple)
      3. Ticker or name contains query anywhere

    Returns a list of dicts: [{"ticker": "AAPL", "name": "Apple Inc."}, ...]
    Returns an empty list if query is blank.
    """
    query = query.strip().upper()
    if not query:
        return []

    starts_ticker, starts_name, contains = [], [], []

    for ticker, info in TICKER_INFO.items():
        name_upper = info["name"].upper()

        if ticker.startswith(query):
            starts_ticker.append((ticker, info["name"]))
        elif name_upper.startswith(query):
            starts_name.append((ticker, info["name"]))
        elif query in ticker or query in name_upper:
            contains.append((ticker, info["name"]))

    ordered = starts_ticker + starts_name + contains
    return [{"ticker": t, "name": n} for t, n in ordered[:max_results]]
