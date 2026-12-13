.DEFAULT_GOAL := help
.PHONY: help install lint format test data all clean

help:
	@echo "install  sync the environment"
	@echo "lint     ruff check and format check"
	@echo "format   apply ruff fixes and formatting"
	@echo "test     run the test suite"
	@echo "data     fetch raw data"
	@echo "all      rebuild every derived output"
	@echo "clean    remove caches"

install:
	uv sync

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest

data:
	uv run python -c "from pathlib import Path; from nowcast import market; d = Path('research/data/raw'); market.fetch_prices(d); market.fetch_fx(d)"
	uv run python -m nowcast.freight

all:
	uv run python -m nowcast.panel
	uv run python -m nowcast.model
	uv run python -m nowcast.evaluate
	uv run python -m nowcast.backtest

clean:
	rm -rf .pytest_cache .ruff_cache
	find . -name __pycache__ -type d -not -path "./.venv/*" -prune -exec rm -rf {} +
