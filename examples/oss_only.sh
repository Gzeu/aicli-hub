#!/usr/bin/env bash
# ──────────────────────────────────────────────────────────────────
# aicli-hub: OSS-only workflow (zero paid API keys needed if using Ollama)
# ──────────────────────────────────────────────────────────────────

set -e

echo "=== Installing OSS providers ==="
aicli install --type multi-provider --dry-run

echo "=== OSS providers status ==="
aicli list --oss

TASK="Refactor the trading bot entry module to use async/await throughout.
  Keep the same public API. Add retry logic for order placement."

echo "=== OSS parallel run ==="
aicli task \
  --task "$TASK" \
  --strategy oss \
  --output results_oss.json

echo "=== Local-only (Ollama, no cloud) ==="
aicli task \
  --task "$TASK" \
  --strategy local \
  --output results_local.json
