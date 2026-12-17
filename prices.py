import yfinance as yf
import pandas as pd


def get_price_data(ticker, period="6mo"):
    """
    Downloads daily OHLCV (Open, High, Low, Close, Volume) price history
    for a single ticker from Yahoo Finance.

    period="6mo" means "give me the last 6 months of daily data" - we use
    6 months instead of exactly 90 days because we need EXTRA history
    behind our 50-day moving average so we can later check if THAT average
    itself is rising or falling over time.
    """
    stock = yf.Ticker(ticker)
    history = stock.history(period=period, interval="1d")

    # If yfinance couldn't find the ticker, or there's no trading data
    # (e.g. newly listed, delisted, or a typo in the symbol), it returns
    # an empty table. We check for that explicitly rather than letting
    # later code crash with a confusing error.
    if history.empty:
        print(f"WARNING: No data returned for {ticker}")
        return None

    return history


if __name__ == "__main__":
    data = get_price_data("SHOP.TO")
    if data is not None:
        print(f"Got {len(data)} rows of data for SHOP.TO")
        print(data.tail())  # show the last 5 rows so we can eyeball it