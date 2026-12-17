import os
import pandas as pd
from indicators import add_moving_average, add_rsi, add_price_return, add_volume_ratio
from scorer import calculate_scores

CACHE_DIR = "price_cache"
MIN_ROWS_REQUIRED = 70  # need ~70 days of history for MA50 + its 10-day slope to be valid


def load_cached_data(ticker):
    """
    Reads a cached price CSV for one ticker back into a DataFrame.
    Returns None if the file doesn't exist or fails to load.
    """
    safe_filename = ticker.replace(".", "_") + ".csv"
    filepath = os.path.join(CACHE_DIR, safe_filename)

    if not os.path.exists(filepath):
        return None

    try:
        df = pd.read_csv(filepath, index_col="Date", parse_dates=True)
    except Exception as e:
        print(f"  ERROR loading {ticker}: {e}")
        return None

    return df


def score_one_stock(ticker):
    """
    Full pipeline for ONE stock: load data -> add indicators -> calculate score.
    Returns a dict of results (including the ticker name), or None if the
    stock should be skipped (not enough data, or some other failure).
    """
    df = load_cached_data(ticker)

    if df is None:
        return None

    if len(df) < MIN_ROWS_REQUIRED:
        return None  # not enough history to trust MA50/slope calculations

    df = add_moving_average(df, window=50)
    df = add_rsi(df, window=14)
    df = add_price_return(df, window=10)
    df = add_volume_ratio(df, window=20)

    try:
        result = calculate_scores(df)
    except Exception as e:
        print(f"  ERROR scoring {ticker}: {e}")
        return None

    result["Ticker"] = ticker
    return result


def run_full_screen(tickers):
    """
    Runs score_one_stock() over every ticker in the list, collects all
    successful results into one big DataFrame, sorted best-to-worst by
    TotalScore.
    """
    all_results = []
    skipped = []

    for i, ticker in enumerate(tickers):
        result = score_one_stock(ticker)
        if result is None:
            skipped.append(ticker)
            continue
        all_results.append(result)

    results_df = pd.DataFrame(all_results)

    # Reorder columns so Ticker and TotalScore are easy to see first,
    # then sort by TotalScore, highest (best opportunity) first.
    column_order = ["Ticker", "TotalScore", "Close", "Score_PriceVsMA", "%AboveMA50",
                     "Score_MASlope", "MASlope%_10", "Score_Price_Rise", "PriceChange%_10",
                     "Score_VolumeRatio", "VolumeRatio_20", "Score_RSI", "MA_50"]
    results_df = results_df[column_order]
    results_df = results_df.sort_values("TotalScore", ascending=False)
    results_df = results_df.reset_index(drop=True)

    print(f"\n--- SCREEN SUMMARY ---")
    print(f"Scored: {len(all_results)} / {len(tickers)}")
    print(f"Skipped (insufficient data or errors): {len(skipped)} / {len(tickers)}")

    return results_df, skipped


if __name__ == "__main__":
    # Build the ticker list from the files we already have cached, rather
    # than re-downloading the XIC list - this is faster for repeated runs
    # while we're testing.
    cached_tickers = [
        f.replace("_TO.csv", ".TO").replace("_", ".", f.count("_") - 1)
        for f in os.listdir(CACHE_DIR) if f.endswith(".csv")
    ]

    results_df, skipped = run_full_screen(cached_tickers)

    pd.set_option("display.float_format", "{:.1f}".format)
    pd.set_option("display.width", 150)

    print("\n--- TOP 15 RANKED ---")
    print(results_df.head(15).to_string(index=False))
