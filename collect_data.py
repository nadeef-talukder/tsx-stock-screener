import os
import time
import pandas as pd
from tickers import get_tsx_tickers
from prices import get_price_data

# Folder where we'll save each stock's price history as a CSV file,
# so we don't have to re-download from Yahoo every single time we test code.
CACHE_DIR = "price_cache"


def collect_all_prices(tickers, period="6mo", delay_seconds=0.3):
    """
    Loops over every ticker, downloads its price history, and saves it
    to a local CSV file in CACHE_DIR. Returns a summary of successes/failures.

    delay_seconds: a small pause between each download. This is polite to
    Yahoo's servers and reduces the chance of getting rate-limited (blocked
    for making too many requests too fast).
    """
    # Create the cache folder if it doesn't already exist.
    os.makedirs(CACHE_DIR, exist_ok=True)

    successes = []
    failures = []

    for i, ticker in enumerate(tickers):
        print(f"[{i+1}/{len(tickers)}] Fetching {ticker}...")

        try:
            data = get_price_data(ticker, period=period)
        except Exception as e:
            # Catches network errors, Yahoo Finance hiccups, etc.
            # We don't want ONE bad ticker to crash the entire 225-stock loop.
            print(f"  ERROR fetching {ticker}: {e}")
            failures.append(ticker)
            continue

        if data is None:
            failures.append(ticker)
            continue

        # Save this stock's data to its own CSV file, named after the ticker.
        # Example: price_cache/SHOP.TO.csv
        safe_filename = ticker.replace(".", "_") + ".csv"
        filepath = os.path.join(CACHE_DIR, safe_filename)
        data.to_csv(filepath)

        successes.append(ticker)

        # Small pause so we don't hammer Yahoo's servers with 225 requests
        # in rapid succession.
        time.sleep(delay_seconds)

    print("\n--- COLLECTION SUMMARY ---")
    print(f"Success: {len(successes)} / {len(tickers)}")
    print(f"Failed:  {len(failures)} / {len(tickers)}")
    if failures:
        print("Failed tickers:", failures)

    return successes, failures


if __name__ == "__main__":
    tickers = get_tsx_tickers()
    collect_all_prices(tickers)