"""Reproduce the two vector figures used in the Danube report."""

import os
from pathlib import Path
import tempfile

# Supports ephemeral environments where the default font cache is read-only.
os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "mpl-dunare-energie"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
INK = "#26333b"
GRID = "#d9dfe1"
BLUE = "#245c89"
TEAL = "#13776c"
RUST = "#ac4f29"
PURPLE = "#794f91"
MM = 1 / 25.4
MODELS = {
    "price_ro": "România",
    "price_region": "Regional",
    "price_west": "Vest",
    "price_ro_west": "România + Vest",
}


def decimal_comma(value, _position):
    return f"{value:g}".replace("-", "−").replace(".", ",")


def price_effects():
    scores = pd.read_csv(RESULTS / "prices_daily_scores.csv")
    scores = scores[(scores.period == "all") & scores.model.isin(MODELS)]
    fig, axes = plt.subplots(1, 3, figsize=(174 * MM, 63 * MM), sharex=True, sharey=True)
    fig.subplots_adjust(left=.19, bottom=.26, top=.80, right=.985, wspace=.16)
    for ax, horizon in zip(axes, (1, 3, 7)):
        series = scores[scores.horizon == horizon].set_index("model").loc[list(MODELS)]
        if len(series) != len(MODELS) or series.n.nunique() != 1:
            raise ValueError(f"Unmatched price models for h={horizon}")
        ax.axvline(0, color=INK, linewidth=.9)
        ax.set_axisbelow(True)
        ax.yaxis.grid(color=GRID, linewidth=.6)
        for y, row in enumerate(series.itertuples()):
            ax.hlines(y, row.ci_low, row.ci_high, color=BLUE, linewidth=1.6)
            ax.vlines([row.ci_low, row.ci_high], y - .08, y + .08,
                      color=BLUE, linewidth=.9)
            ax.plot(row.delta_mae_cm, y, marker="o", markersize=4.4, color=BLUE)
        unit = "zi" if horizon == 1 else "zile"
        ax.set_title(f"{horizon} {unit} · n = {series.n.iloc[0]}", size=9.6, pad=6)
        ax.set_yticks(range(4), labels=MODELS.values())
        ax.tick_params(axis="y", length=0, pad=6)
        ax.set_xlim(min(-1.6, scores.ci_low.min() - .08),
                    max(1.15, scores.ci_high.max() + .08))
        ax.xaxis.set_major_locator(FixedLocator([-1, 0, 1]))
        ax.xaxis.set_major_formatter(FuncFormatter(decimal_comma))
        ax.spines["left"].set_visible(False)
    axes[0].set_ylim(3.35, -.35)
    fig.text(.586, .055, "Diferență față de eroarea absolută medie a modelului hidrologic (cm)",
             ha="center", size=9.1)
    save(fig, "price_effects.pdf")


def river_lags():
    lags = pd.read_csv(ROOT / "data" / "water_lags.csv")
    lags = lags[(lags.period == "2023-2025") & (lags.lag_days <= 10)]
    routes = [
        ("prahovo_h_cm", "stage_cm", "Prahovo → Novo Selo (nivel)", TEAL, "o", "-"),
        ("smederevo_q_m3s", "discharge_m3_s", "Smederevo → Novo Selo (debit)", BLUE, "s", "--"),
        ("brza_palanka_h_cm", "prahovo_h_cm", "Brza Palanka → Prahovo (nivel)", RUST, "^", "-."),
        ("pfelling_h_cm", "stage_cm", "Pfelling → Novo Selo (nivel)", PURPLE, "D", ":"),
    ]
    fig, ax = plt.subplots(figsize=(174 * MM, 83 * MM))
    fig.subplots_adjust(left=.11, bottom=.18, top=.79, right=.975)
    for source, target, label, color, marker, style in routes:
        rows = lags[(lags.upstream == source) & (lags.downstream == target)].sort_values("lag_days")
        if list(rows.lag_days) != list(range(11)):
            raise ValueError(f"Incomplete 0–10 day lag curve: {source}, {target}")
        ax.plot(rows.lag_days, rows.r, label=label, color=color, marker=marker,
                markersize=4, linestyle=style, linewidth=1.5, markeredgewidth=.5)
    ax.set_xlim(-.12, 10.12)
    ax.set_xticks(range(11))
    ax.set_ylim(-.3, .82)
    ax.set_yticks([-.2, 0, .2, .4, .6, .8])
    ax.yaxis.set_major_formatter(FuncFormatter(decimal_comma))
    ax.set_axisbelow(True)
    ax.yaxis.grid(color=GRID, linewidth=.6)
    ax.axhline(0, color=INK, linewidth=.8)
    ax.set_xlabel("Întârzierea între variația din amonte și cea din aval (zile)")
    ax.set_ylabel("Corelație Pearson")
    ax.legend(loc="lower center", bbox_to_anchor=(.50, 1.055), ncol=2, frameon=False,
              columnspacing=1.8, handlelength=2.2, handletextpad=.6, borderaxespad=0, fontsize=8.6)
    save(fig, "river_lags.pdf")


def save(fig, name):
    fig.savefig(RESULTS / name, metadata={"Creator": "dunare-energie/scripts/figures.py",
                                         "CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9.2, "text.color": INK,
        "axes.labelcolor": INK, "axes.edgecolor": "#8f999f", "axes.linewidth": .65,
        "xtick.color": INK, "ytick.color": INK, "xtick.major.size": 3,
        "ytick.major.size": 3, "axes.spines.top": False, "axes.spines.right": False,
        "pdf.fonttype": 42,
    })
    price_effects()
    river_lags()
