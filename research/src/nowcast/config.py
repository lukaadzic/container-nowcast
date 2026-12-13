"""Fixed parameters. Values and reasons are logged in docs/decisions.md."""

from pathlib import Path

CUTOFF_DAYS = 5
MAX_LAG_PERIODS = 6
MIN_TRAIN_QUARTERS = 8
RIDGE_ALPHA = 1.0
COST_BPS_PER_SIDE = 25
DERIVED_DIR = Path("research/data/derived")
