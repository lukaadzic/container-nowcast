import pandas as pd
import pytest

from nowcast import schemas
from nowcast.schemas import SchemaError

DAY = pd.Timestamp("2025-03-31")


def frame(**columns) -> pd.DataFrame:
    return pd.DataFrame({name: [value] for name, value in columns.items()})


def fundamentals() -> pd.DataFrame:
    return frame(
        carrier="ZIM",
        fiscal_period_end=DAY,
        report_date=DAY,
        revenue_basis="group",
        revenue_usd=1.0,
        volume_teu=float("nan"),
        ebit_usd=1.0,
        reported_currency="USD",
        fx_rate=1.0,
        source_url="https://example.com",
    )


def freight() -> pd.DataFrame:
    return frame(index_id="SCFI", obs_date=DAY, pub_date=DAY, value=1.0)


def prices() -> pd.DataFrame:
    return frame(carrier="ZIM", date=DAY, adj_close_usd=1.0, volume=1.0)


def panel(lags: int = 2) -> pd.DataFrame:
    df = frame(
        carrier="ZIM",
        fiscal_period_end=DAY,
        report_date=DAY,
        cutoff_date=DAY,
        rate_per_teu_usd=1.0,
        revenue_usd=1.0,
        volume_teu=1.0,
    )
    return df.assign(**{f"freight_lag_{i}": 1.0 for i in range(lags)})


def nowcasts() -> pd.DataFrame:
    return frame(
        carrier="ZIM",
        fiscal_period_end=DAY,
        cutoff_date=DAY,
        model="ols",
        revenue_pred_usd=1.0,
        rate_per_teu_pred_usd=1.0,
    )


def backtest() -> pd.DataFrame:
    return frame(
        carrier="ZIM",
        fiscal_period_end=DAY,
        signal=1.0,
        position=1,
        entry_date=DAY,
        exit_date=DAY,
        gross_ret=0.01,
        net_ret=0.01,
    )


# name, valid frame, a column whose dtype the validator must check
CASES = [
    ("fundamentals", fundamentals, "revenue_usd"),
    ("freight", freight, "obs_date"),
    ("prices", prices, "carrier"),
    ("panel", panel, "rate_per_teu_usd"),
    ("nowcasts", nowcasts, "cutoff_date"),
    ("backtest", backtest, "position"),
]
contract = pytest.mark.parametrize(
    ("name", "build", "typed_column"), CASES, ids=[c[0] for c in CASES]
)


def validate(name: str, df: pd.DataFrame) -> pd.DataFrame:
    return getattr(schemas, f"validate_{name}")(df)


@contract
def test_valid_frame_is_returned_unchanged(name, build, typed_column):
    df = build()
    assert validate(name, df) is df


@contract
def test_missing_column_raises(name, build, typed_column):
    with pytest.raises(SchemaError, match="missing columns"):
        validate(name, build().drop(columns=typed_column))


@contract
def test_extra_column_raises(name, build, typed_column):
    with pytest.raises(SchemaError, match="unexpected columns"):
        validate(name, build().assign(extra=1.0))


@contract
def test_wrong_dtype_raises(name, build, typed_column):
    df = build()
    df[typed_column] = "x" if df[typed_column].dtype.kind != "O" else 1.5
    with pytest.raises(SchemaError, match=typed_column):
        validate(name, df)


@contract
def test_duplicate_key_raises(name, build, typed_column):
    df = build()
    with pytest.raises(SchemaError, match="duplicate"):
        validate(name, pd.concat([df, df], ignore_index=True))


def test_same_key_different_model_is_not_a_duplicate():
    df = pd.concat([nowcasts(), nowcasts().assign(model="naive")], ignore_index=True)
    schemas.validate_nowcasts(df)


def test_revenue_basis_must_be_segment_or_group():
    schemas.validate_fundamentals(fundamentals().assign(revenue_basis="segment"))
    with pytest.raises(SchemaError, match="revenue_basis"):
        schemas.validate_fundamentals(fundamentals().assign(revenue_basis="liner"))


@pytest.mark.parametrize("df", [panel(lags=1), panel(lags=5)], ids=["k0", "k4"])
def test_panel_accepts_any_contiguous_lag_count(df):
    schemas.validate_panel(df)


@pytest.mark.parametrize(
    "rename",
    [
        {"freight_lag_0": "freight_lag_2"},
        {"freight_lag_0": "freight_lag_1", "freight_lag_1": "freight_lag_2"},
    ],
    ids=["gap", "no_lag_0"],
)
def test_panel_lags_must_start_at_zero_and_be_contiguous(rename):
    with pytest.raises(SchemaError, match="freight_lag"):
        schemas.validate_panel(panel().rename(columns=rename))


def test_panel_lags_must_be_float():
    with pytest.raises(SchemaError, match="freight_lag_1"):
        schemas.validate_panel(panel().assign(freight_lag_1=1))


def test_panel_without_lags_raises():
    with pytest.raises(SchemaError, match="freight_lag"):
        schemas.validate_panel(panel().drop(columns=["freight_lag_0", "freight_lag_1"]))
