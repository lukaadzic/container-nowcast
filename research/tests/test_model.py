import numpy as np
import pandas as pd
import pytest

from nowcast.model import fit_predict
from nowcast.schemas import validate_panel

N = 40


def make_panel(n: int = N, lags: int = 6) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    freight = rng.normal(100, 10, size=(n, lags))
    rate = (
        500
        + 2 * freight[:, :3].mean(axis=1)
        + freight[:, 3:6].mean(axis=1)
        + rng.normal(0, 0.01, n)
    )
    volume = 100.0 + np.arange(n)
    end = pd.date_range("2010-03-31", periods=n, freq="QE")
    df = pd.DataFrame(
        {
            "carrier": "maersk",
            "fiscal_period_end": end,
            "report_date": end + pd.Timedelta(days=40),
            "rate_per_teu_usd": rate,
            "revenue_usd": rate * volume,
            "volume_teu": volume,
        }
    )
    df.insert(3, "cutoff_date", df["report_date"] - pd.offsets.BDay(5))
    for j in range(lags):
        df[f"freight_lag_{j}"] = freight[:, j]
    return validate_panel(df)


def rows(nowcasts: pd.DataFrame, model: str) -> pd.DataFrame:
    return nowcasts[nowcasts["model"] == model].set_index("fiscal_period_end")


def test_dl_recovers_lag_weights():
    panel = make_panel()
    dl = rows(fit_predict(panel, 8, alpha=1e-6), "dl")
    truth = panel.set_index("fiscal_period_end")["rate_per_teu_usd"]
    late = dl.index[-10:]
    rel_err = (dl.loc[late, "rate_per_teu_pred_usd"] / truth[late] - 1).abs()
    assert rel_err.max() < 0.01


def test_later_rows_do_not_change_earlier_predictions():
    panel = make_panel()
    full = fit_predict(panel, 8)
    cut = panel.iloc[:30]
    head = fit_predict(cut, 8)
    expected = full[full["fiscal_period_end"] <= cut["fiscal_period_end"].max()]
    pd.testing.assert_frame_equal(head.reset_index(drop=True), expected.reset_index(drop=True))


def test_quarter_reported_after_cutoff_is_not_used():
    panel = make_panel()
    t = 20
    late = panel.copy()
    late.loc[t - 1, "report_date"] = late.loc[t, "cutoff_date"] + pd.Timedelta(days=1)
    late.loc[t - 1, ["rate_per_teu_usd", "revenue_usd"]] = 1e9

    quarter = late.loc[t, "fiscal_period_end"]
    naive = rows(fit_predict(late, 8), "naive").loc[quarter]
    assert naive["rate_per_teu_pred_usd"] == panel.loc[t - 2, "rate_per_teu_usd"]
    assert naive["revenue_pred_usd"] == panel.loc[t - 2, "revenue_usd"]

    without = late.drop(index=t - 1)
    dl_late = rows(fit_predict(late, 8), "dl").loc[quarter]
    dl_without = rows(fit_predict(without, 8), "dl").loc[quarter]
    assert dl_late["rate_per_teu_pred_usd"] == pytest.approx(dl_without["rate_per_teu_pred_usd"])


def test_no_output_without_seasonal_row_or_enough_history():
    panel = make_panel()
    quarters = fit_predict(panel, 8)["fiscal_period_end"]
    assert quarters.min() == panel.loc[8, "fiscal_period_end"]

    gap = panel.drop(index=4)  # quarter 8 now has no same quarter last year
    gap_quarters = fit_predict(gap, 8)["fiscal_period_end"]
    assert panel.loc[8, "fiscal_period_end"] not in set(gap_quarters)
    assert panel.loc[9, "fiscal_period_end"] in set(gap_quarters)


def test_every_model_covers_the_same_quarters():
    nowcasts = fit_predict(make_panel(), 8)
    quarters = nowcasts.groupby("model")["fiscal_period_end"].apply(list)
    assert quarters["naive"] == quarters["seasonal"] == quarters["dl"]


def test_lag_count_must_be_a_multiple_of_three():
    with pytest.raises(ValueError):
        fit_predict(make_panel(lags=4), 8)
