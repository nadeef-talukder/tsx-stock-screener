import pandas as pd


def add_moving_average(df, window=50, column="Close"):
    """
    Adds a moving average column to a price DataFrame.

    df: a DataFrame with at least a 'Close' column (like what get_price_data() returns)
    window: how many days to average over (50 for our medium-term trend filter)
    column: which price column to average (we use 'Close' - the final price
            at end of each trading day, which is the standard reference price
            most indicators are built on)

    Returns the same DataFrame with a new column added, e.g. 'MA_50'.
    """
    ma_column_name = f"MA_{window}"

    # pandas' rolling() creates a "sliding window" of the given size over
    # the data, and .mean() computes the average within that window for
    # every row. This is the moving average, computed for EVERY day at once
    # - far faster and simpler than writing a manual loop ourselves.
    df[ma_column_name] = df[column].rolling(window=window).mean()

    return df


def add_rsi(df, window=14, column="Close"):
    """
    Adds an RSI (Relative Strength Index) column to a price DataFrame.

    df: a DataFrame with at least a 'Close' column
    window: how many days to calculate RSI over (14 is the standard convention)
    column: which price column to base RSI on

    Returns the same DataFrame with a new 'RSI_14' column added.
    """
    rsi_column_name = f"RSI_{window}"

    # Step 1: calculate the day-to-day price change.
    # .diff() subtracts each row's value from the row before it -
    # e.g. if Close went 100 -> 103 -> 101, diff() gives us [NaN, 3, -2]
    delta = df[column].diff()

    # Step 2: split into "gains" and "losses".
    # .clip(lower=0) keeps positive values as-is, but turns any negative
    # value into 0. This isolates just the UP days (gains).
    gains = delta.clip(lower=0)

    # For losses, we do the opposite: flip the sign first (-delta), then
    # clip negative values to 0. This isolates DOWN days, expressed as
    # positive numbers (e.g. a -2 price move becomes a "loss" of 2).
    losses = (-delta).clip(lower=0)

    # Step 3: calculate the rolling average gain and average loss over
    # the chosen window (14 days), exactly like we did for the moving
    # average earlier.
    avg_gain = gains.rolling(window=window).mean()
    avg_loss = losses.rolling(window=window).mean()

    # Step 4: calculate Relative Strength (RS) = average gain / average loss.
    # We guard against division by zero (a stock with ZERO down days in
    # the window) by replacing any 0 in avg_loss with a tiny number first.
    rs = avg_gain / avg_loss.replace(0, 0.0001)

    # Step 5: convert RS into the final 0-100 RSI scale.
    rsi = 100 - (100 / (1 + rs))

    df[rsi_column_name] = rsi

    return df

def add_price_return(df, window=10, column="Close"):
    """
    Adds a percentage price-return column: how much the price has changed
    over the last `window` trading days.

    df: a DataFrame with at least a 'Close' column
    window: how many days back to compare against (we'll use 10, matching
            the upper end of your strategy's "5-10 day" rule)

    Returns the same DataFrame with a new column, e.g. 'Return_10'.
    """
    return_column_name = f"Return_{window}"

    # .shift(window) moves the entire column down by `window` rows - so
    # shifted[today] = original_value[window days ago]. This lets us
    # directly compare "today" to "N days ago" row by row.
    price_n_days_ago = df[column].shift(window)

    # Standard percentage change formula: (new - old) / old * 100
    df[return_column_name] = (df[column] - price_n_days_ago) / price_n_days_ago * 100

    return df


def add_volume_ratio(df, window=20, column="Volume"):
    """
    Adds a volume-ratio column: today's volume divided by the average
    volume over the last `window` days.

    df: a DataFrame with at least a 'Volume' column
    window: how many days to average volume over (20 is roughly one
            trading month, a reasonable "normal" baseline)

    Returns the same DataFrame with a new column, e.g. 'VolumeRatio_20'.
    """
    ratio_column_name = f"VolumeRatio_{window}"

    avg_volume = df[column].rolling(window=window).mean()

    df[ratio_column_name] = df[column] / avg_volume

    return df

if __name__ == "__main__":
    test_df = pd.read_csv("price_cache/SHOP_TO.csv", index_col="Date", parse_dates=True)
    test_df = add_moving_average(test_df, window=50)
    test_df = add_rsi(test_df, window=14)
    test_df = add_price_return(test_df, window=10)
    test_df = add_volume_ratio(test_df, window=20)

    # pd.set_option changes how pandas DISPLAYS numbers in this terminal
    # session - it does NOT round or modify the actual underlying data.
    # "%.2f" means: show floating-point numbers with exactly 2 decimal places.
    pd.set_option("display.float_format", "{:.2f}".format)

    print(test_df[["Close", "MA_50", "RSI_14", "Return_10", "VolumeRatio_20"]].tail(10))
