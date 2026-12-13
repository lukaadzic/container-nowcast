"""One row per carrier-quarter: rate per TEU and the freight index as known at the cutoff."""

from pathlib import Path

import pandas as pd

from nowcast import freight as freight_data
from nowcast import fundamentals as fundamentals_data
from nowcast import market
from nowcast.schemas import validate_panel

__all__ = ["build_panel"]

# docs/decisions.md: "COSCO enters the rate-per-TEU model from 2018 Q3 onward."
MODEL_START = {"cosco": "2018-09-30"}


def build_panel(
    cutoff_days: int,
    max_lag_periods: int,
    *,
    fundamentals: pd.DataFrame | None = None,
    freight: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Rows keep only freight observations published on or before report_date - cutoff_days."""
    if fundamentals is None:
        fundamentals = fundamentals_data.load_fundamentals(
            market.load_fx(Path("research/data/raw"))
        )
    if freight is None:
        freight = freight_data.load_freight()
    freight = freight[freight["index_id"] == freight_data.DEFAULT_SERIES[0]]

    df = fundamentals.dropna(subset=["revenue_usd", "volume_teu"])
    df = df[df["volume_teu"] != 0]
    for carrier, start in MODEL_START.items():
        df = df[(df["carrier"] != carrier) | (df["fiscal_period_end"] >= start)]
    df = df[["carrier", "fiscal_period_end", "report_date", "revenue_usd", "volume_teu"]].copy()
    # ponytail: weekdays only, exchange holidays are ignored
    df["cutoff_date"] = df["report_date"] - pd.offsets.BDay(cutoff_days)
    df["rate_per_teu_usd"] = df["revenue_usd"] / df["volume_teu"]

    lags = []
    for cutoff in df["cutoff_date"]:
        known = freight[freight["pub_date"] <= cutoff].sort_values("obs_date", ascending=False)
        newest = known["value"].head(max_lag_periods).reset_index(drop=True)
        lags.append(newest.reindex(range(max_lag_periods)).to_numpy())  # NaN pads short history
    lag_columns = [f"freight_lag_{i}" for i in range(max_lag_periods)]
    df[lag_columns] = pd.DataFrame(lags, index=df.index, columns=lag_columns, dtype=float)

    df = df.dropna(subset=lag_columns).sort_values(["carrier", "fiscal_period_end"])
    columns = [
        "carrier",
        "fiscal_period_end",
        "report_date",
        "cutoff_date",
        "rate_per_teu_usd",
        "revenue_usd",
        "volume_teu",
        *lag_columns,
    ]
    return validate_panel(df[columns].reset_index(drop=True))


if __name__ == "__main__":
    from nowcast import config

    panel = build_panel(config.CUTOFF_DAYS, config.MAX_LAG_PERIODS)
    config.DERIVED_DIR.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(config.DERIVED_DIR / "panel.parquet", index=False)
    print(f"{len(panel)} rows")
