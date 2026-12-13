"""Expanding-window nowcasts of revenue and rate per TEU, using only data public at each cutoff."""

import numpy as np
import pandas as pd

from nowcast import config
from nowcast.panel import build_panel
from nowcast.schemas import validate_nowcasts

__all__ = ["fit_predict"]

GROUP = 3  # monthly lags averaged into one feature, about one quarter


def _information_set(panel: pd.DataFrame, carrier: str, cutoff: pd.Timestamp) -> pd.DataFrame:
    """Rows of the carrier already reported by the cutoff: the only data a model may see."""
    return panel[(panel["carrier"] == carrier) & (panel["report_date"] <= cutoff)]


def _ridge_predict(x: np.ndarray, y: np.ndarray, x_new: np.ndarray, alpha: float) -> float:
    mean, std = x.mean(axis=0), x.std(axis=0)
    std[std == 0] = 1.0
    z = (x - mean) / std
    beta = np.linalg.solve(z.T @ z + alpha * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    return float(y.mean() + ((x_new - mean) / std) @ beta)


def fit_predict(
    panel: pd.DataFrame, min_train_quarters: int, *, alpha: float = config.RIDGE_ALPHA
) -> pd.DataFrame:
    lag_columns = [c for c in panel.columns if c.startswith("freight_lag_")]
    if len(lag_columns) % GROUP:
        raise ValueError(f"max_lag_periods must be a multiple of {GROUP}, got {len(lag_columns)}")
    features = pd.DataFrame(
        panel[lag_columns].to_numpy().reshape(len(panel), -1, GROUP).mean(axis=2),
        index=panel.index,
    )

    rows = []
    for t, row in panel.iterrows():
        known = _information_set(panel, row["carrier"], row["cutoff_date"])
        year_ago = known[
            known["fiscal_period_end"] == row["fiscal_period_end"] - pd.DateOffset(years=1)
        ]
        if len(known) < min_train_quarters or year_ago.empty:
            continue
        seasonal = year_ago.iloc[0]
        latest = known.loc[known["fiscal_period_end"].idxmax()]
        dl_rate = _ridge_predict(
            features.loc[known.index].to_numpy(),
            known["rate_per_teu_usd"].to_numpy(),
            features.loc[t].to_numpy(),
            alpha,
        )
        for model, rate, revenue in [
            ("naive", latest["rate_per_teu_usd"], latest["revenue_usd"]),
            ("seasonal", seasonal["rate_per_teu_usd"], seasonal["revenue_usd"]),
            ("dl", dl_rate, dl_rate * seasonal["volume_teu"]),
        ]:
            rows.append(
                {
                    "carrier": row["carrier"],
                    "fiscal_period_end": row["fiscal_period_end"],
                    "cutoff_date": row["cutoff_date"],
                    "model": model,
                    "revenue_pred_usd": revenue,
                    "rate_per_teu_pred_usd": rate,
                }
            )
    return validate_nowcasts(
        pd.DataFrame(
            rows,
            columns=[
                "carrier",
                "fiscal_period_end",
                "cutoff_date",
                "model",
                "revenue_pred_usd",
                "rate_per_teu_pred_usd",
            ],
        )
    )


if __name__ == "__main__":
    panel = build_panel(config.CUTOFF_DAYS, config.MAX_LAG_PERIODS)
    nowcasts = fit_predict(panel, config.MIN_TRAIN_QUARTERS).sort_values(
        ["carrier", "fiscal_period_end", "model"]
    )
    config.DERIVED_DIR.mkdir(parents=True, exist_ok=True)
    nowcasts.to_parquet(config.DERIVED_DIR / "nowcasts.parquet", index=False)
    print(nowcasts.groupby(["model", "carrier"]).size().unstack("model"))
