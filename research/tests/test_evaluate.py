import math

import pandas as pd
import pytest

from nowcast.evaluate import evaluate

QUARTERS = pd.date_range("2020-03-31", periods=4, freq="QE")
ACTUAL_RATE = 100.0

# Predicted rate per quarter; absolute errors against 100 are the numbers beside them.
PREDS = {
    "a": {  # volume 1
        "dl": [101, 99, 104, 98],  # 1, 1, 4, 2
        "naive": [102, 96, 102, 104],  # 2, 4, 2, 4
        "seasonal": [103, 101, 99, 95],  # 3, 1, 1, 5
    },
    "b": {  # volume 2
        "dl": [101, 99, 101, 103],  # 1, 1, 1, 3
        "naive": [104, 102, 103, 101],  # 4, 2, 3, 1
        "seasonal": [101, 99, 101, 103],
    },
}
VOLUME = {"a": 1.0, "b": 2.0}


def make_inputs(carriers=("a", "b")) -> tuple[pd.DataFrame, pd.DataFrame]:
    nowcasts, actuals = [], []
    for c in carriers:
        for i, q in enumerate(QUARTERS):
            actuals.append((c, q, ACTUAL_RATE * VOLUME[c], VOLUME[c]))
            for model, rates in PREDS[c].items():
                nowcasts.append(
                    (c, q, q + pd.Timedelta(days=30), model, rates[i] * VOLUME[c], float(rates[i]))
                )
    return (
        pd.DataFrame(
            nowcasts,
            columns=[
                "carrier",
                "fiscal_period_end",
                "cutoff_date",
                "model",
                "revenue_pred_usd",
                "rate_per_teu_pred_usd",
            ],
        ),
        pd.DataFrame(
            actuals, columns=["carrier", "fiscal_period_end", "revenue_usd", "volume_teu"]
        ),
    )


def test_mae_and_mape_pooled_and_per_carrier():
    result = evaluate(*make_inputs())["rate_per_teu"]["models"]
    # carrier a dl errors 1,1,4,2 on 100; carrier b dl errors 1,1,1,3
    assert result["dl"]["carriers"]["a"] == pytest.approx({"n": 4, "mae": 2.0, "mape": 2.0})
    assert result["dl"]["carriers"]["b"] == pytest.approx({"n": 4, "mae": 1.5, "mape": 1.5})
    assert result["dl"]["pooled"] == pytest.approx({"n": 8, "mae": 1.75, "mape": 1.75})
    assert result["naive"]["carriers"]["a"] == pytest.approx({"n": 4, "mae": 3.0, "mape": 3.0})


def test_revenue_target_uses_revenue_units():
    result = evaluate(*make_inputs())["revenue"]["models"]["dl"]
    # carrier b has volume 2, so its revenue errors are double its rate errors
    assert result["carriers"]["a"] == pytest.approx({"n": 4, "mae": 2.0, "mape": 2.0})
    assert result["carriers"]["b"] == pytest.approx({"n": 4, "mae": 3.0, "mape": 1.5})
    assert result["pooled"] == pytest.approx({"n": 8, "mae": 2.5, "mape": 1.75})


def test_beat_share_is_strict_and_counts_carrier_quarters():
    shares = evaluate(*make_inputs(("a",)))["rate_per_teu"]["beat_share"]
    # dl - naive = -1, -3, 2, -2 -> 3 of 4; dl - seasonal = -2, 0, 3, -3 -> the tie is not a win
    assert shares["naive"] == {"share": 0.75, "n": 4}
    assert shares["seasonal"] == {"share": 0.5, "n": 4}


def test_dm_by_hand_with_hln_factor():
    dm = evaluate(*make_inputs(("a",)))["rate_per_teu"]["dm"]["naive"]["carriers"]["a"]
    # d = -1, -3, 2, -2: mean -1, sample variance 14/3, n = 4.
    # DM = -1 / sqrt((14/3) / 4) = -0.92582; HLN factor sqrt(3/4) -> -0.80178
    assert dm["n"] == 4
    assert dm["mean_diff"] == -1.0
    assert dm["dm_stat"] == pytest.approx(-math.sqrt(18 / 7) / 2)
    assert dm["p_value"] == pytest.approx(0.48131, abs=1e-5)  # two-sided t, 3 df


def test_pooled_dm_averages_carriers_per_quarter_first():
    dm = evaluate(*make_inputs())["rate_per_teu"]["dm"]["naive"]["pooled"]
    # a: d = -1, -3, 2, -2; b: d = -3, -1, -2, 2 -> quarterly means -2, -2, 0, 0.
    # n is 4 quarters, not 8 rows; sample variance 4/3; DM = -1 / sqrt(1/3) * sqrt(3/4) = -1.5
    assert dm["n"] == 4
    assert dm["mean_diff"] == -1.0
    assert dm["dm_stat"] == pytest.approx(-1.5)
    assert dm["p_value"] == pytest.approx(0.23058, abs=1e-5)


def test_missing_actual_raises():
    nowcasts, actuals = make_inputs()
    with pytest.raises(ValueError, match="without actuals"):
        evaluate(nowcasts, actuals.iloc[1:])
