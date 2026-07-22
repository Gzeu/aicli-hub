#!/usr/bin/env bash
# Example: complex multi-agent task for trading system development

TASK="Implement a Kalman filter-based regime detection module in Python.
      Requirements:
      - Use numpy/scipy
      - Output: bull/bear/sideways regime signal
      - Include unit tests
      - Type hints throughout"

# Option 1: Parallel - get all perspectives
aicli multi claude aider opencode gemini \
  --task "$TASK" \
  --output results_parallel.json

# Option 2: Pipeline - plan -> implement -> review
aicli multi claude aider codex \
  --task "$TASK" \
  --pipeline \
  --output results_pipeline.json

# Option 3: Smart task, OSS only (free)
aicli task \
  --task "$TASK" \
  --strategy oss \
  --output results_oss.json
