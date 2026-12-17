import pandas as pd
from indicators import add_moving_average, add_rsi, add_price_return, add_volume_ratio

# --- Tunable thresholds (change these anytime to adjust strategy behavior) ---
MA_PCT_FOR_FULL_SCORE = 10.0     # Rule 1: % above MA50 that earns full 20 pts
MA_SLOPE_LOOKBACK = 10           # Rule 2: how many days back we check MA50's slope
MA_SLOPE_PCT_FOR_FULL_SCORE = 3.0  # Rule 2: % MA50 has risen over that lookback for full 20 pts
RETURN_PCT_FOR_FULL_SCORE = 10.0   # Rule 3: % 10-day return for full 20 pts
VOLUME_RATIO_FOR_FULL_SCORE = 2.0  # Rule 4: volume ratio for full 20 pts
RSI_IDEAL_LOW = 50               # Rule 5: bottom of the ideal RSI zone
RSI_IDEAL_HIGH = 70              # Rule 5: top of the ideal RSI zone

POINTS_PER_RULE = 20  # 5 rules x 20 = 100 max score


def scale_score(value, zero_point, full_point, max_points=POINTS_PER_RULE):
    """
    Generic linear scaling helper: converts a raw value into a 0-to-max_points
    score, where `zero_point` maps to 0 and `full_point` maps to max_points.
    Values beyond full_point are capped at max_points (no bonus for "too much").
    Values below zero_point are capped at 0 (no negative points).
    """
    if pd.isna(value):
        return 0.0  # if we don't have enough data to calculate this, score it as 0, not "unknown"

    fraction = (value - zero_point) / (full_point - zero_point)
    fraction = max(0.0, min(1.0, fraction))  # clamp between 0 and 1
    return fraction * max_points


def score_rsi(rsi_value):
    """
    Special-case scoring for RSI: full points exactly in the middle of the
    ideal zone (50-70), tapering down toward the edges, and dropping further
    outside the zone entirely.
    """
    if pd.isna(rsi_value):
        return 0.0

    ideal_center = (RSI_IDEAL_LOW + RSI_IDEAL_HIGH) / 2  # = 60

    if RSI_IDEAL_LOW <= rsi_value <= RSI_IDEAL_HIGH:
        # Inside the ideal zone: score based on closeness to the center (60).
        # At the exact center -> full points. At either edge (50 or 70) -> 75% credit.
        distance_from_center = abs(rsi_value - ideal_center)
        max_distance = (RSI_IDEAL_HIGH - RSI_IDEAL_LOW) / 2  # = 10
        fraction = 1 - (0.25 * (distance_from_center / max_distance))
        return fraction * POINTS_PER_RULE
    else:
        # Outside the ideal zone: score drops off the further away you get.
        if rsi_value < RSI_IDEAL_LOW:
            distance = RSI_IDEAL_LOW - rsi_value
        else:
            distance = rsi_value - RSI_IDEAL_HIGH
        # Lose full credit entirely once 20+ points away from the nearest edge.
        fraction = max(0.0, 0.75 - (distance / 20) * 0.75)
        return fraction * POINTS_PER_RULE


def calculate_scores(df):
    """
    Takes a price DataFrame that already has all indicators calculated,
    and adds individual rule scores plus a TotalScore column.
    Only operates on the LAST row (most recent day) - that's the row
    we actually care about for today's trading decision.
    """
    latest = df.iloc[-1]  # the most recent day's data

    # --- Rule 1: Price vs MA50 ---
    pct_above_ma = (latest["Close"] - latest["MA_50"]) / latest["MA_50"] * 100
    score_1 = scale_score(pct_above_ma, zero_point=0, full_point=MA_PCT_FOR_FULL_SCORE)

    # --- Rule 2: MA50 slope (is it rising?) ---
    ma_n_days_ago = df["MA_50"].iloc[-1 - MA_SLOPE_LOOKBACK]
    ma_slope_pct = (latest["MA_50"] - ma_n_days_ago) / ma_n_days_ago * 100
    score_2 = scale_score(ma_slope_pct, zero_point=0, full_point=MA_SLOPE_PCT_FOR_FULL_SCORE)

    # --- Rule 3: Return_10 ---
    score_3 = scale_score(latest["Return_10"], zero_point=0, full_point=RETURN_PCT_FOR_FULL_SCORE)

    # --- Rule 4: Volume Ratio ---
    score_4 = scale_score(latest["VolumeRatio_20"], zero_point=1.0, full_point=VOLUME_RATIO_FOR_FULL_SCORE)

    # --- Rule 5: RSI in ideal zone ---
    score_5 = score_rsi(latest["RSI_14"])

    total_score = score_1 + score_2 + score_3 + score_4 + score_5

    return {
        "Close": round(latest["Close"], 2),
        "Score_PriceVsMA": round(score_1, 1),
        "%AboveMA50": round(pct_above_ma, 2),
        "Score_MASlope": round(score_2, 1),
        "MASlope%_10": round(ma_slope_pct, 2),
        "Score_Price_Rise": round(score_3, 1),
        "PriceChange%_10": round(latest["Return_10"], 2),
        "Score_VolumeRatio": round(score_4, 1),
        "VolumeRatio_20": round(latest["VolumeRatio_20"], 2),
        "Score_RSI": round(score_5, 1),
        "MA_50": round(latest["MA_50"], 2),
        "TotalScore": round(total_score, 1),
    }


if __name__ == "__main__":
    test_df = pd.read_csv("price_cache/SHOP_TO.csv", index_col="Date", parse_dates=True)
    test_df = add_moving_average(test_df, window=50)
    test_df = add_rsi(test_df, window=14)
    test_df = add_price_return(test_df, window=10)
    test_df = add_volume_ratio(test_df, window=20)

    result = calculate_scores(test_df)

    for key, value in result.items():
        print(f"{key}: {value}")
