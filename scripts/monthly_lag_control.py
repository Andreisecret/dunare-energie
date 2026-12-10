"""Compare INS generation with water observations from the same historical month.

Run from the project root with python scripts/monthly_lag_control.py.
A positive gain is a reduction in mean absolute error after adding generation.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from study import DATA, OUT, backtest, water_panel


def forecasts():
    water = water_panel()
    daily = water.stage_cm.resample("MS")
    stage = daily.mean()
    stage = stage.where(daily.count() == stage.index.days_in_month)
    flow = water.smederevo_q_m3s.resample("MS").mean()
    phase = 2 * np.pi * stage.index.month / 12
    frame = pd.DataFrame(dict(stage=stage, change=stage.diff(), last_stage=daily.last(),
                              upstream=flow, sin_year=np.sin(phase), cos_year=np.cos(phase)))
    primary = list(frame)
    frame["past_stage"] = stage.shift(2)
    frame["past_flow"] = flow.shift(2)
    lagged_water = ["past_stage", "past_flow"]

    ins = pd.read_csv(DATA / "generation_ro_ins_monthly.csv", index_col="month",
                      parse_dates=["month", "published_on"]).reindex(stage.index)
    generation = ins.hydro_gwh.div(ins.index.days_in_month).shift(2)
    end = pd.Series(stage.index + pd.offsets.MonthEnd(0), index=stage.index)
    frame["generation"] = generation.where(ins.published_on.shift(2) <= end)
    frame["target"] = stage.shift(-1) - stage
    frame["target_date"] = stage.index + pd.offsets.MonthBegin(1)
    models = {
        "water_generation": ["generation"],
        "water_lags": lagged_water,
        "water_lags_generation": lagged_water + ["generation"],
    }
    return backtest(frame, primary, models, horizon=1, label="ins_lag_control",
                    frequency="monthly", test_start=2022)


def summarize(results):
    pairs = [("water", "water_generation"), ("water_lags", "water_lags_generation")]
    output = []
    for window, first, last in [("primary", 2024, 2025), ("earlier_diagnostic", 2022, 2023)]:
        sample = results[results.year.between(first, last)]
        if sample.empty:
            continue
        parts = [("all", sample), *sample.groupby("year")]
        for year, part in parts:
            errors = part.assign(ae=(part.prediction - part.target).abs()).pivot(
                index="origin", columns="model", values="ae")
            for baseline, extended in pairs:
                benefit = errors[baseline] - errors[extended]
                output.append(dict(window=window, year=year, n=len(benefit),
                    n_train=int(part.n_train.iloc[0]) if year != "all" else None,
                    water_model=baseline, with_generation=extended,
                    water_mae_cm=errors[baseline].mean(), with_generation_mae_cm=errors[extended].mean(),
                    gain_cm=benefit.mean(), months_improved=(benefit > 0).sum(),
                    months_tied=(benefit == 0).sum(), months_worse=(benefit < 0).sum()))
    return pd.DataFrame(output)


if __name__ == "__main__":
    scores = summarize(forecasts())
    OUT.mkdir(exist_ok=True)
    scores.to_csv(OUT / "monthly_lag_control.csv", index=False, float_format="%.4f")
    print(scores.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
