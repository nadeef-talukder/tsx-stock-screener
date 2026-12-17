import requests
import pandas as pd
from io import StringIO

# This is the public CSV file iShares publishes daily with all current
# holdings of their XIC ETF, which tracks the S&P/TSX Capped Composite Index.
# It's not an "official" TSX data feed, but it's free, accurate, and updated daily.
XIC_HOLDINGS_URL = "https://www.blackrock.com/ca/investors/en/products/239837/ishares-sptsx-capped-composite-index-etf/1464253357814.ajax?fileType=csv&fileName=XIC_holdings&dataType=fund"


def clean_ticker_for_yahoo(raw_ticker):
    """
    Converts a TSX-official ticker (e.g. 'TECK.B') into the format
    Yahoo Finance expects (e.g. 'TECK-B.TO').
    """
    if "." in raw_ticker:
        base, suffix = raw_ticker.split(".", 1)
        return f"{base}-{suffix}.TO"
    else:
        return f"{raw_ticker}.TO"


# Known non-equity rows that sometimes appear in the XIC holdings export:
# cash positions (denominated in a currency code) and internal fund
# placeholder codes that aren't real publicly traded tickers.
KNOWN_NON_EQUITY_TICKERS = {"CAD", "USD", "MLPFT"}


def is_likely_real_equity_ticker(raw_ticker):
    """
    Basic sanity filter to drop non-equity / junk rows that sometimes
    appear in ETF holdings files.
    """
    if raw_ticker in ("", "nan"):
        return False
    base = raw_ticker.split(".")[0]
    if base in KNOWN_NON_EQUITY_TICKERS:
        return False
    if not base.isalpha():
        return False
    if len(base) > 6:
        return False
    return True

def get_tsx_tickers():
    """
    Downloads the XIC ETF holdings CSV and extracts TSX ticker symbols,
    converted into the format Yahoo Finance expects.
    """
    response = requests.get(XIC_HOLDINGS_URL, timeout=15)
    response.raise_for_status()
    raw_text = response.text

    lines = raw_text.split("\n")
    header_row_index = None
    for i, line in enumerate(lines):
        if line.startswith("Ticker"):
            header_row_index = i
            break

    if header_row_index is None:
        raise ValueError("Could not find the 'Ticker' header row in the downloaded file.")

    csv_data = "\n".join(lines[header_row_index:])
    df = pd.read_csv(StringIO(csv_data))

    df = df.dropna(subset=["Ticker"])
    raw_tickers = df["Ticker"].astype(str).str.strip().tolist()

    yahoo_tickers = [
        clean_ticker_for_yahoo(t)
        for t in raw_tickers
        if is_likely_real_equity_ticker(t)
    ]

    return yahoo_tickers


if __name__ == "__main__":
    tickers = get_tsx_tickers()
    print(f"Found {len(tickers)} TSX tickers.")
    print("First 10:", tickers[:10])
