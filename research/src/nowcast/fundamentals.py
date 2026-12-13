"""Load the hand-written per-carrier fundamentals CSVs into the fundamentals contract."""

from pathlib import Path

import pandas as pd

from nowcast.schemas import validate_fundamentals

__all__ = ["load_fundamentals"]

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "data" / "fundamentals"

_RAW_COLUMNS = [
    "carrier",
    "fiscal_period_end",
    "report_date",
    "revenue_basis",
    "revenue_local",
    "ebit_local",
    "volume",
    "volume_unit",
    "reported_currency",
    "source_url",
    "note",
]
_REQUIRED = [
    "carrier",
    "fiscal_period_end",
    "report_date",
    "revenue_basis",
    "reported_currency",
    "source_url",
]
_OUTPUT = [
    "carrier",
    "fiscal_period_end",
    "report_date",
    "revenue_basis",
    "revenue_usd",
    "volume_teu",
    "ebit_usd",
    "reported_currency",
    "fx_rate",
    "source_url",
]
_REVENUE_BASES = {"segment", "group"}
_TEU_PER_UNIT = {"TEU": 1.0, "FFE": 2.0}


def _check(path: Path, bad: pd.Series, message: str) -> None:
    if bad.any():
        row = int(bad.idxmax()) + 2  # 1-based, after the header line
        raise ValueError(f"{path.name} row {row}: {message}")


def _quarter_average(fx: pd.DataFrame, currency: str, end: pd.Timestamp) -> float:
    start = end - pd.DateOffset(months=3)
    rates = fx.loc[(fx["currency"] == currency) & (fx["date"] > start) & (fx["date"] <= end)]
    if rates.empty:
        raise ValueError(f"no {currency} fx rates in the quarter ending {end.date()}")
    return float(rates["usd_per_unit"].mean())


def _load_file(path: Path, fx: pd.DataFrame) -> pd.DataFrame:
    raw = pd.read_csv(path, dtype=str)
    if list(raw.columns) != _RAW_COLUMNS:
        raise ValueError(f"{path.name}: columns must be {_RAW_COLUMNS}, got {list(raw.columns)}")
    raw["source_url"] = raw["source_url"].str.strip().replace("", pd.NA)
    for column in _REQUIRED:
        _check(path, raw[column].isna(), f"{column} is empty")
    _check(path, raw["carrier"] != path.stem, f"carrier must equal the file name {path.stem!r}")
    _check(
        path, ~raw["revenue_basis"].isin(_REVENUE_BASES), "revenue_basis must be segment or group"
    )

    try:
        for column in ["fiscal_period_end", "report_date"]:
            raw[column] = pd.to_datetime(raw[column], format="ISO8601")
        numbers = ["revenue_local", "ebit_local", "volume"]
        raw[numbers] = raw[numbers].apply(pd.to_numeric)
    except ValueError as err:
        raise ValueError(f"{path.name}: {err}") from err

    _check(
        path, raw["report_date"] <= raw["fiscal_period_end"], "report_date must follow period end"
    )
    _check(path, raw["revenue_local"] <= 0, "revenue must be positive")
    _check(path, raw.duplicated(["carrier", "fiscal_period_end"]), "duplicate carrier and period")
    has_volume = raw["volume"].notna() | raw["volume_unit"].notna()
    _check(
        path, has_volume & ~raw["volume_unit"].isin(_TEU_PER_UNIT), "volume_unit must be TEU or FFE"
    )

    pairs = raw[["reported_currency", "fiscal_period_end"]].drop_duplicates()
    rates = {
        (currency, end): 1.0 if currency == "USD" else _quarter_average(fx, currency, end)
        for currency, end in pairs.itertuples(index=False)
    }
    raw["fx_rate"] = [
        rates[key] for key in zip(raw["reported_currency"], raw["fiscal_period_end"], strict=True)
    ]
    raw["revenue_usd"] = raw["revenue_local"] * 1e6 * raw["fx_rate"]
    raw["ebit_usd"] = raw["ebit_local"] * 1e6 * raw["fx_rate"]
    raw["volume_teu"] = raw["volume"] * raw["volume_unit"].map(_TEU_PER_UNIT)
    return raw[_OUTPUT]


def load_fundamentals(fx: pd.DataFrame, path: Path = DEFAULT_PATH) -> pd.DataFrame:
    """Read every ``*.csv`` in ``path`` and return the validated fundamentals frame.

    ``fx`` has columns ``currency``, ``date`` and ``usd_per_unit``; each non-USD row is
    converted at the simple average of the daily rates over its fiscal quarter.
    """
    files = sorted(path.glob("*.csv"))
    if not files:
        raise ValueError(f"no fundamentals CSVs in {path}")
    frame = pd.concat([_load_file(file, fx) for file in files], ignore_index=True)
    frame = frame.sort_values(["carrier", "fiscal_period_end"], ignore_index=True)
    return validate_fundamentals(frame)
