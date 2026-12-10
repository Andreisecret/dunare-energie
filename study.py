"""Historical forecast comparisons for Danube stages at Novo Selo."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "results"


def water_panel():
    def dated(name):
        frame = pd.read_csv(DATA / name, index_col="date", parse_dates=True)
        if not frame.index.is_unique:
            raise ValueError(f"Duplicate observation dates in {name}")
        return frame.sort_index()
    return dated("water_novo_selo.csv").join(dated("water_serbia.csv")).asfreq("D")


def hydrology(water):
    day = water.index.dayofyear
    stage = water.stage_cm
    frame = pd.DataFrame(dict(stage=stage, rise1=stage.diff(), rise3=stage.diff(3),
        inflow=water.smederevo_q_m3s, inflow_change=water.smederevo_q_m3s.diff(3),
        sin_year=np.sin(2*np.pi*day/365.25), cos_year=np.cos(2*np.pi*day/365.25)),
        index=water.index)
    for weekday in range(6):
        frame[f"weekday_{weekday}"] = (water.index.dayofweek == weekday).astype(float)
    return frame


def describe_daily(signals, stage, name):
    rows = []
    for zone, x in signals.items():
        for days in (0, 1, 3, 7):
            for transform, a, b in (("level", x, stage.shift(-days)),
                                     ("daily_change", x.diff(), stage.diff().shift(-days))):
                matched = pd.concat([a,b], axis=1).dropna()
                if len(matched) >= 30:
                    rows.append(dict(signal=zone,lead_days=days,transform=transform,n=len(matched),
                        r=matched.iloc[:,0].corr(matched.iloc[:,1])))
    pd.DataFrame(rows).to_csv(OUT/(name+"_correlations.csv"),index=False,float_format="%.4f")


def fit_predict(train, test, columns):
    # Ridge with unit penalty on standardised features, unpenalised intercept.
    x = train[columns].to_numpy(dtype=float)
    m, s = x.mean(axis=0), x.std(axis=0)
    s[s < 1e-8] = 1.0
    x = (x - m)/s
    y = train["target"].to_numpy()
    beta = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ (y-y.mean()))
    return y.mean() + ((test[columns].to_numpy()-m)/s) @ beta


def backtest(frame, base, models, horizon, label, frequency="daily", test_start=2024):
    all_cols = list(dict.fromkeys(base + [c for extras in models.values() for c in extras]))
    full = frame[["target", "target_date", *all_cols]].dropna()
    result = []
    for year in range(test_start, 2026):
        boundary = pd.Timestamp(year, 1, 1)
        train = full[full.target_date < boundary]
        test = full[(full.index >= boundary) & (full.target_date < pd.Timestamp(year+1, 1, 1))]
        if len(train) < (24 if frequency == "monthly" else 90) or test.empty:
            continue
        preds = {"persistence": np.zeros(len(test)), "water": fit_predict(train,test,base)}
        for name, extra in models.items():
            preds[name] = fit_predict(train, test, base + extra)
        part = test[["target", "target_date"]].copy()
        for name, values in preds.items():
            part[name] = values
        part = part.rename_axis("origin").reset_index().melt(
            id_vars=["origin", "target_date", "target"], var_name="model", value_name="prediction")
        part = part.assign(experiment=label, horizon=horizon, year=year, n_train=len(train))
        result.append(part)
    return pd.concat(result, ignore_index=True) if result else pd.DataFrame()


def forward_daily(water, extra, models, name):
    base = hydrology(water)
    features = base.join(extra)
    results = []
    for h in (1, 3, 7):
        f = features.assign(target=water.stage_cm.shift(-h)-water.stage_cm,
                            target_date=water.index + pd.Timedelta(days=h))
        results.append(backtest(f, list(base), models, h, name))
    return pd.concat(results,ignore_index=True)


def prices(water):
    price = pd.read_csv(DATA/"price_daily.csv", parse_dates=["date"]).pivot(
        index="date", columns="zone", values="eur_mwh").reindex(water.index)
    def basket(names):
        return price[names].mean(axis=1, skipna=False)
    # Each delivery day's auction precedes delivery. Use the first delivery day
    # only, also for the 3- and 7-day forecasts.
    regional = basket(["AT", "HU", "DE"])
    west = basket(["DE", "FR", "ES", "NL"])
    panel = pd.DataFrame({"ro": price.RO, "region": regional, "west": west})
    describe_daily(panel,water.stage_cm,"price")
    feat = pd.DataFrame(index=panel.index)
    for name in panel:
        feat[name] = panel[name].shift(-1)
        feat[name+"_change"] = panel[name].shift(-1)-panel[name]
    models = {"price_ro":["ro","ro_change"], "price_region":["region","region_change"],
              "price_west":["west","west_change"],
              "price_ro_west":["ro","ro_change","west","west_change"]}
    return forward_daily(water, feat, models, "prices_daily")


def month_models(water, df, tag, observed_dates=None):
    df["month"] = pd.to_datetime(df.month)
    power = df.pivot(index="month", columns="country", values="hydro_gwh").sort_index().asfreq("MS")
    # GWh/day avoids month-length effects.
    power = power.div(power.index.days_in_month, axis=0)
    stage = water.stage_cm.resample("MS").mean()
    stage = stage.where(water.stage_cm.resample("MS").count() == stage.index.days_in_month)
    power = power.reindex(stage.index)
    corr = []
    for country in power:
        for lag in (0, 1, 2):
            x = power[country].shift(lag)
            for name, a, b in (("level", x, stage), ("year_change", x.diff(12), stage.diff(12))):
                matched = pd.concat([a,b], axis=1).dropna()
                if len(matched) >= 12:
                    corr.append(dict(country=country, lead_months=lag, transform=name, n=len(matched),
                                     r=matched.iloc[:,0].corr(matched.iloc[:,1])))
    pd.DataFrame(corr).to_csv(OUT/(tag+"_correlations.csv"), index=False, float_format="%.4f")
    base = pd.DataFrame(dict(stage=stage, change=stage.diff(),
        last_stage=water.stage_cm.resample("MS").last(),
        upstream=water.smederevo_q_m3s.resample("MS").mean(),
        sin_year=np.sin(2*np.pi*stage.index.month/12), cos_year=np.cos(2*np.pi*stage.index.month/12)))
    # At end of month t, use generation from t-2. A calendar delay assumption,
    # not proof of the original availability of every revised monthly value.
    x = power.shift(2)
    if observed_dates is not None:
        # A published YTD difference is usable once both required releases exist.
        released = observed_dates.reindex(x.index).shift(2)
        end_of_month = pd.Series(x.index + pd.offsets.MonthEnd(0), index=x.index)
        x = x.where(released.le(end_of_month, axis=0))
    frame = base.join(x)
    frame["target"] = stage.shift(-1)-stage
    frame["target_date"] = stage.index + pd.offsets.MonthBegin(1)
    results = []
    for country in power:
        models = {"gen_"+country:[country]}
        results.append(backtest(frame,list(base),models,1,tag+"_"+country,"monthly"))
    if "AT" in power and "RO" in power:
        results.append(backtest(frame,list(base),{"gen_RO":["RO"],"gen_RO_AT":["RO","AT"]},
                                1,tag+"_joint","monthly"))
    return pd.concat(results,ignore_index=True)


def german_upper_danube():
    df = pd.read_csv(DATA/"alternative_monthly.csv")
    df = df[df.country == "DE"].copy()
    pfelling = pd.read_csv(DATA/"water_pfelling.csv", index_col="date",parse_dates=True)
    if not pfelling.index.is_unique:
        raise ValueError("Duplicate Pfelling observations")
    stage = pfelling.pfelling_h_cm.resample("MS").mean()
    series = df.set_index(pd.to_datetime(df.month)).hydro_gwh.reindex(stage.index)
    series = series.div(stage.index.days_in_month)
    rows = []
    for label, h, p in (("level",stage,series),("year_change",stage.diff(12),series.diff(12))):
        x = pd.concat([h,p],axis=1).dropna()
        rows.append(dict(station="Pfelling",country="DE",transform=label,n=len(x),
                         r=x.iloc[:,0].corr(x.iloc[:,1])))
    pd.DataFrame(rows).to_csv(OUT/"pfelling_monthly.csv",index=False,float_format="%.4f")


def plant_checks(water):
    pair = pd.read_csv(DATA/"gabcikovo_annual.csv")
    numeric = pair[["bratislava_5140_mean_discharge_m3_s","gabcikovo_plant_generation_mwh"]]
    estimates = [dict(series="Gabcikovo_Bratislava",frequency="annual",n=len(numeric),
                      r=numeric.iloc[:,0].corr(numeric.iloc[:,1]))]
    at = pd.read_csv(DATA/"austria_run_of_river_chart.csv",index_col="month",parse_dates=True)
    m = at.iloc[:,0].div(at.index.days_in_month)
    w = water.stage_cm.resample("MS").mean().reindex(m.index)
    estimates.append(dict(series="Austrian_run_of_river_Novo_Selo",frequency="monthly",n=len(m),
                          r=m.corr(w)))
    pd.DataFrame(estimates).to_csv(OUT/"plant_checks.csv",index=False,float_format="%.4f")


def ro_monthly(water):
    source = pd.read_csv(DATA/"generation_ro_ins_monthly.csv")
    source["country"] = "RO"
    availability = pd.DataFrame(
        {"RO": pd.to_datetime(source.published_on, errors="raise").to_numpy()},
        index=pd.to_datetime(source.month),
    )
    den = pd.read_csv(DATA / "energy_ro_monthly_reports.csv")
    paired = source.merge(den, on="month", suffixes=("_ins", "_den"), validate="one_to_one")
    months = pd.to_datetime(paired.month)
    stage = water.stage_cm.resample("MS").mean()
    common = pd.DataFrame({
        "INS": paired.hydro_gwh_ins / months.dt.days_in_month,
        "DEN": paired.hydro_gwh_den / months.dt.days_in_month,
        "Novo_Selo": months.map(stage),
    }).dropna()
    common.corr().rename_axis("series").to_csv(OUT / "ro_source_check.csv", float_format="%.4f")
    results = month_models(water, source, "monthly_ins", availability)
    sample = results.pivot(index="target_date", columns="model", values="prediction")
    target = results.drop_duplicates("target_date").set_index("target_date").target
    sample.sub(target, axis=0).abs().rename_axis(columns=None).to_csv(
        OUT / "monthly_ins_absolute_errors_cm.csv", float_format="%.4f"
    )
    return results


def intervals(diff, seed=91):
    # Sample contiguous fortnight blocks from unbroken calendar sequences.
    rng = np.random.default_rng(seed)
    diff = diff.sort_index()
    n = len(diff)
    blocks = [diff.iloc[i:i+14].to_numpy() for i in range(n-13)
              if diff.index[i+13]-diff.index[i] == pd.Timedelta(days=13)]
    if len(blocks) < 14:
        return np.nan, np.nan
    blocks = np.array(blocks)
    boot = rng.integers(len(blocks), size=(2000, (n+13)//14))
    sample = blocks[boot].reshape(len(boot),-1)[:,:n].mean(axis=1)
    return tuple(np.quantile(sample,[.025,.975]))


def summarize(results):
    rows = []
    for (experiment,h), task in results.groupby(["experiment","horizon"]):
        for split, t in [("all",task), *[(str(y),p) for y,p in task.groupby("year")]]:
            residuals = t.assign(error=t.prediction-t.target).pivot(
                index="origin", columns="model", values="error").sort_index()
            for name, errors in residuals.items():
                diff = errors.abs()-residuals.water.abs()
                lo, hi = (intervals(diff) if split=="all" and not experiment.startswith("monthly")
                          else (np.nan,np.nan))
                rows.append(dict(experiment=experiment,horizon=h,period=split,model=name,n=len(errors),
                    mae_cm=errors.abs().mean(),rmse_cm=np.sqrt(np.mean(errors**2)),
                    delta_mae_cm=diff.mean(), ci_low=lo, ci_high=hi))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tests",nargs="*",help="water, prices, monthly, ro_monthly or generation")
    args = parser.parse_args()
    selected = args.tests or ["water","prices","monthly","ro_monthly"]
    OUT.mkdir(exist_ok=True)
    water = water_panel()
    results = []
    for test in selected:
        if test == "water":
            data = forward_daily(water, pd.DataFrame(index=water.index), {}, "water_daily")
        elif test == "prices":
            data = prices(water)
        elif test == "monthly":
            german_upper_danube()
            plant_checks(water)
            data = month_models(water,pd.read_csv(DATA/"alternative_monthly.csv"),"monthly")
        elif test == "ro_monthly":
            data = ro_monthly(water)
        elif test == "generation":
            gen = pd.read_csv(DATA/"energy_ro_daily_mw.csv", index_col="date",parse_dates=True)
            gen = gen.loc[gen.status == "complete", "hydro_mean_mw"].reindex(water.index)
            describe_daily(gen.to_frame(),water.stage_cm,"generation")
            gen = gen.shift(1)
            feat = pd.DataFrame({"hydro":gen, "hydro_change":gen.diff()})
            data = forward_daily(water,feat,{"gen_RO":["hydro","hydro_change"]},"generation_daily")
        else:
            parser.error(f"Unknown experiment: {test}")
        if not data.empty:
            results.append(data)
    if not results:
        raise SystemExit("No out-of-sample observations.")
    for result in results:
        prefix = result.experiment.iloc[0]
        if prefix.startswith("monthly_"):
            prefix = prefix.rsplit("_",1)[0]
        summarize(result).to_csv(OUT/(prefix+"_scores.csv"),index=False,float_format="%.4f")


if __name__ == "__main__":
    main()
