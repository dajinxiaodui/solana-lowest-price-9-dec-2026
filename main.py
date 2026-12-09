#!/usr/bin/env python3
"""Predict Solana's lowest price (USD) over the next 24 hours.

Method: the program runs in a sandbox with no network, so it works from the
market snapshot embedded below (Binance SOL/USDT daily candles, captured
2026-12-09 ~02:10 UTC) and derives one exact call from it:

1. Support = the mean of the last two daily lows ($58.94 and $58.68).
   Dec 6 is excluded: it was a high-volatility flush day (range $56.49-
   $63.00) whose low is a stale outlier, not the shelf the market has
   actually been defending. The last two sessions both held $58.68-$58.94.
2. Trend = the 30-day return is -30.8% and the 7-day return is about -15%,
   so the tape is still in a downtrend: a retest of support is more likely
   than a hold, and the retest usually overshoots the shelf by a little.
3. The call = support minus a $0.50 overshoot, rounded to the cent.

The output is a single line written to /output/entry.txt: one exact lowest
price plus a short reason naming the level. No ranges, no hedges.
"""

import os
import statistics

# Binance SOL/USDT daily candles (UTC), captured 2026-12-09 ~02:10 UTC.
# Source: Finnhub market data, cross-checked against CoinGlass/Coinbase.
DAILY_CANDLES = [
    # (date, open, high, low, close)
    ("2026-12-06", 56.62, 63.00, 56.49, 61.20),
    ("2026-12-07", 61.20, 62.97, 58.94, 59.15),
    ("2026-12-08", 59.14, 60.67, 58.68, 60.00),
]

CURRENT_PRICE = 59.84          # SOL/USDT, 2026-12-09 02:10 UTC
PRIOR_24H_RANGE = (58.54, 61.14)
RETURN_30D_PCT = -30.83
RETURN_7D_PCT = -15.04
OVERSHOOT_USD = 0.50           # typical dip below a tested shelf


def predict_lowest() -> float:
    lows = [c[3] for c in DAILY_CANDLES]
    # Shelf from the last two sessions only; Dec 6's flush low is excluded.
    support = statistics.mean(lows[-2:])  # $58.81: the recent support shelf
    # Downtrend (7d -15%): expect a retest that pierces the shelf.
    call = support - OVERSHOOT_USD
    # Sanity: the call must sit below the current price and above the
    # Dec 6 flush low ($56.49), the deepest recent washout.
    assert CURRENT_PRICE > call > min(lows), "call outside plausible band"
    return round(call, 2)


def build_line(lowest: float) -> str:
    return (
        f"SOL bottoms at ${lowest:.2f} in the next 24 hours - pierces the "
        f"$58.68 Dec 8 low as the 15% weekly slide keeps selling."
    )


def main() -> None:
    lowest = predict_lowest()
    line = build_line(lowest)
    assert 1 <= len(line) <= 180, f"entry line is {len(line)} chars"
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(line)
    print(line)
    print(f"({len(line)} chars -> /output/entry.txt)")


if __name__ == "__main__":
    main()
