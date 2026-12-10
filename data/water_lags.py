"""Reproduce the daily water-to-water correlations with Python and pandas."""

from pathlib import Path

import pandas as pd


DATA = Path(__file__).resolve().parent
PAIRS = [
    ("brza_palanka_h_cm", "prahovo_h_cm", 10),
    ("prahovo_h_cm", "stage_cm", 10),
    ("smederevo_q_m3s", "discharge_m3_s", 10),
    ("pfelling_h_cm", "prahovo_h_cm", 21),
    ("pfelling_h_cm", "stage_cm", 21),
]


def main():
    serbia = pd.read_csv(DATA / "water_serbia.csv", index_col="date", parse_dates=True)
    novo = pd.read_csv(DATA / "water_novo_selo.csv", index_col="date", parse_dates=True)
    pfelling = pd.read_csv(DATA / "water_pfelling.csv", index_col="date", parse_dates=True)
    delta = serbia.join(novo, validate="one_to_one").join(pfelling, validate="one_to_one").asfreq("D").diff()
    periods = [("2019-2022", 2019, 2022), ("2023-2025", 2023, 2025)]
    periods += [(str(y), y, y) for y in range(2019, 2026)]
    results = []
    for source, target, max_lag in PAIRS:
        shifted = pd.DataFrame({lag: delta[source].shift(lag) for lag in range(max_lag + 1)})
        # Use the same days for each lag, retaining the actual gaps in the calendar.
        matched = shifted.join(delta[target]).dropna()
        for label, start, end in periods:
            sample = matched.loc[str(start):str(end)]
            if len(sample) < 3:
                continue
            for lag in range(max_lag + 1):
                r = sample[lag].corr(sample[target])
                results.append((label, source, target, lag, len(sample), r))
    pd.DataFrame(
        results, columns=["period", "upstream", "downstream", "lag_days", "pairs", "r"]
    ).to_csv(DATA / "water_lags.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
