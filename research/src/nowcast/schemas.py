"""Validators for the file contracts passed between pipeline stages."""

import re

import pandas as pd
from pandas.api import types

__all__ = [
    "SchemaError",
    "validate_backtest",
    "validate_freight",
    "validate_fundamentals",
    "validate_nowcasts",
    "validate_panel",
    "validate_prices",
]


class SchemaError(ValueError):
    """A frame does not match its data contract."""


_KINDS = {
    "string": types.is_string_dtype,
    "date": types.is_datetime64_any_dtype,
    "float": types.is_float_dtype,
    "int": types.is_integer_dtype,
}

_FUNDAMENTALS = {
    "carrier": "string",
    "fiscal_period_end": "date",
    "report_date": "date",
    "revenue_basis": "string",
    "revenue_usd": "float",
    "volume_teu": "float",
    "ebit_usd": "float",
    "reported_currency": "string",
    "fx_rate": "float",
    "source_url": "string",
}
_FREIGHT = {
    "index_id": "string",
    "obs_date": "date",
    "pub_date": "date",
    "value": "float",
}
_PRICES = {
    "carrier": "string",
    "date": "date",
    "adj_close_usd": "float",
    "volume": "float",
}
_PANEL = {
    "carrier": "string",
    "fiscal_period_end": "date",
    "report_date": "date",
    "cutoff_date": "date",
    "rate_per_teu_usd": "float",
    "revenue_usd": "float",
    "volume_teu": "float",
}
_NOWCASTS = {
    "carrier": "string",
    "fiscal_period_end": "date",
    "cutoff_date": "date",
    "model": "string",
    "revenue_pred_usd": "float",
    "rate_per_teu_pred_usd": "float",
}
_BACKTEST = {
    "carrier": "string",
    "fiscal_period_end": "date",
    "signal": "float",
    "position": "int",
    "entry_date": "date",
    "exit_date": "date",
    "gross_ret": "float",
    "net_ret": "float",
}

_REVENUE_BASES = {"segment", "group"}
_LAG_COLUMN = re.compile(r"freight_lag_(0|[1-9]\d*)")


def _check(df: pd.DataFrame, name: str, spec: dict[str, str], keys: list[str]) -> pd.DataFrame:
    if missing := [c for c in spec if c not in df.columns]:
        raise SchemaError(f"{name}: missing columns {missing}")
    if extra := [c for c in df.columns if c not in spec]:
        raise SchemaError(f"{name}: unexpected columns {extra}")
    for column, kind in spec.items():
        if not _KINDS[kind](df[column]):
            raise SchemaError(f"{name}: column {column!r} must be {kind}, got {df[column].dtype}")
    if (dupes := df.duplicated(keys)).any():
        raise SchemaError(f"{name}: {int(dupes.sum())} duplicate rows on key {keys}")
    return df


def validate_fundamentals(df: pd.DataFrame) -> pd.DataFrame:
    _check(df, "fundamentals", _FUNDAMENTALS, ["carrier", "fiscal_period_end"])
    if bad := sorted(set(df["revenue_basis"]) - _REVENUE_BASES):
        raise SchemaError(f"fundamentals: revenue_basis must be segment or group, got {bad}")
    return df


def validate_freight(df: pd.DataFrame) -> pd.DataFrame:
    return _check(df, "freight", _FREIGHT, ["index_id", "obs_date"])


def validate_prices(df: pd.DataFrame) -> pd.DataFrame:
    return _check(df, "prices", _PRICES, ["carrier", "date"])


def validate_panel(df: pd.DataFrame) -> pd.DataFrame:
    lags = sorted(int(m[1]) for c in df.columns if (m := _LAG_COLUMN.fullmatch(str(c))))
    if lags != list(range(len(lags))) or not lags:
        raise SchemaError(f"panel: freight_lag columns must run freight_lag_0..k, got {lags}")
    spec = _PANEL | {f"freight_lag_{i}": "float" for i in lags}
    return _check(df, "panel", spec, ["carrier", "fiscal_period_end"])


def validate_nowcasts(df: pd.DataFrame) -> pd.DataFrame:
    return _check(df, "nowcasts", _NOWCASTS, ["carrier", "fiscal_period_end", "model"])


def validate_backtest(df: pd.DataFrame) -> pd.DataFrame:
    return _check(df, "backtest", _BACKTEST, ["carrier", "fiscal_period_end"])
