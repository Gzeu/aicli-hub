#!/usr/bin/env bash
# ──────────────────────────────────────────────────────────────────
# aicli-hub: Example workflow for quant/trading system development
# George Pricop — github.com/Gzeu/aicli-hub
# ──────────────────────────────────────────────────────────────────

set -e

# Task 1: Parallel comparison - all providers on same coding task
TASK_KALMAN="Implement a Kalman filter regime detection module in Python.
  Requirements:
  - numpy + scipy only (no pandas dependency)
  - Output: bull/bear/sideways signal with confidence 0..1
  - State: position, velocity (2D)
  - Include unit tests with synthetic data
  - Full type hints, docstrings"

echo "=== PARALLEL: All 3 providers on Kalman filter task ==="
aicli multi claude aider opencode \
  --task "$TASK_KALMAN" \
  --output results_kalman_parallel.json

# Task 2: Pipeline - plan → implement → review
TASK_BYBIT="Add WebSocket reconnect logic to Bybit futures order manager.
  - Exponential backoff: 1s, 2s, 4s ... max 60s
  - Max 10 retries then raise CriticalConnectionError
  - Preserve open order state during reconnect
  - Thread-safe"

echo "=== PIPELINE: claude plans, aider implements, codex reviews ==="
aicli multi claude aider codex \
  --task "$TASK_BYBIT" \
  --pipeline \
  --output results_bybit_pipeline.json

# Task 3: Smart task with 'trading' profile
TASK_BACKTEST="Write a vectorized backtest engine:
  - Input: OHLCV pandas DataFrame
  - Strategy: signals column (1=long, -1=short, 0=flat)
  - Output: equity curve, Sharpe ratio, max drawdown, win rate
  - No external backtest libraries (pure numpy/pandas)"

echo "=== PROFILE: trading profile (pipeline) ==="
aicli profile run trading \
  --task "$TASK_BACKTEST" \
  --output results_backtest_profile.json

echo "Done! Check results_*.json for outputs."
