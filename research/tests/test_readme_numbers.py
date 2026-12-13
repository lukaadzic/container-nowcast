"""Every README number is an allowed constant or traces to a derived JSON at displayed precision."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
DERIVED = ROOT / "research/data/derived"

# Non-result constants. Anything else in the README must come from the derived JSON files.
ALLOWED = {
    3.12: "Python version",
    2018: "COSCO sample start (2018 Q3)",
    2020: "Maersk sample start (2020 Q4); start of the excluded window",
    2021: "freight spike year",
    2022: "freight spike year; end of the excluded window",
    3: "quarter number (Q3); 3-print lag robustness",
    4: "quarter number (Q4)",
    5: "cutoff, trading days before results",
    1: "cutoff robustness; alpha 1.0",
    2: "cutoff robustness; 2 TEU per FFE",
    10: "cutoff robustness; H.10 series name",
    6: "freight lags",
    9: "lag robustness",
    8: "burn-in quarters",
    25: "bps cost per side",
    150: "case-study sample threshold",
    200: "placebo draws",
    10000: "bootstrap resamples",
    1e-6: "Yahoo re-fetch float noise",
    0.001: "p-value threshold in the results table",
    11: "robustness configs including the headline (checked below)",
    95: "confidence level in percent",
}


def leaves(node):
    if isinstance(node, dict):
        for v in node.values():
            yield from leaves(v)
    elif isinstance(node, list):
        for v in node:
            yield from leaves(v)
    elif isinstance(node, int | float) and not isinstance(node, bool):
        yield float(node)


def readme_numbers(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)  # code and Mermaid blocks
    text = re.sub(r"<picture>.*?</picture>", "", text, flags=re.S)
    text = re.sub(r"^\[!\[.*$", "", text, flags=re.M)  # badge and screenshot lines
    text = re.sub(r"\]\([^)]*\)", "]", text)  # link targets
    text = re.sub(r"`[^`]*`", "", text)  # inline code
    text = re.sub(r"\d{4}-\d{2}(-\d{2})?", "", text)  # ISO dates and months
    text = text.replace("Apache-2.0", "").replace(",", "")
    return re.findall(r"\d+(?:\.\d+)?(?:e-?\d+)?", text)


def test_every_readme_number_is_traceable():
    files = ("accuracy.json", "backtest_summary.json", "robustness.json", "mechanism.json")
    docs = [json.loads((DERIVED / f).read_text()) for f in files]
    assert len(docs[2]["configs"]) == 11
    pool = {abs(x) * k for d in docs for x in leaves(d) for k in (1, 100)}
    untraced = []
    for token in readme_numbers((ROOT / "README.md").read_text()):
        places = len(token.split(".")[1]) if "." in token else 0
        value = float(token)
        if value in ALLOWED:
            continue
        if not any(round(x, places) == value for x in pool):
            untraced.append(token)
    assert not untraced, f"README numbers with no source: {untraced}"
