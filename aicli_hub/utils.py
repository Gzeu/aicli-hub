"""Utility helpers: logging, output, cost estimation."""
import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from rich.console import Console
from .config import get, CONFIG_DIR

console = Console()

# Rough cost per 1M tokens (input) in USD - as of mid-2026
COST_PER_1M_INPUT = {
    "claude": 3.0,      # claude-sonnet-4
    "codex": 2.5,       # gpt-4.1
    "gemini": 0.35,     # gemini-2.5-flash
    "copilot": 0.0,     # subscription
    "amazonq": 0.0,     # subscription
    "qwen": 0.3,        # qwen-coder
    "grok": 5.0,        # grok-3
    "opencode": 0.0,    # depends on backend
    "aider": 0.0,       # depends on backend
    "kilo": 0.0,        # depends on model
    "goose": 0.0,
    "cline": 0.0,
    "openhands": 0.0,
    "agent-cli": 0.0,   # local
    "ai-cli": 0.0,
    "agentforge": 0.0,
}


def estimate_cost(provider_id: str, approx_tokens: int = 10000) -> str:
    rate = COST_PER_1M_INPUT.get(provider_id, 0.0)
    if rate == 0.0:
        return "subscription / depends on backend"
    cost = (approx_tokens / 1_000_000) * rate
    return f"~${cost:.4f} for {approx_tokens:,} tokens"


def save_run_log(data: Dict[str, Any], prefix: str = "run"):
    """Save run output to ~/.aicli/outputs/ if logging enabled."""
    if not get("log_runs", True):
        return
    output_dir = Path(get("default_output_dir", str(CONFIG_DIR / "outputs")))
    output_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out_file = output_dir / f"{prefix}_{ts}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    console.print(f"[dim]Run log saved: {out_file}[/dim]")
    return str(out_file)


def format_duration(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f}s"
    m, s = divmod(int(seconds), 60)
    return f"{m}m{s:02d}s"


def print_run_summary(results: Dict[str, Any], start_time: float):
    total = time.time() - start_time
    ok = sum(1 for r in results.values() if r.get("status") == "ok")
    err = sum(1 for r in results.values() if r.get("status") == "error")
    skip = sum(1 for r in results.values() if r.get("status") == "not_installed")
    console.print(
        f"\n[bold]Run complete[/bold] in {format_duration(total)} — "
        f"[green]{ok} ok[/green] / [red]{err} error[/red] / [dim]{skip} skipped[/dim]"
    )
