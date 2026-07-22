"""Run providers - single, parallel multi-agent, or sequential pipeline."""
import subprocess
import os
import sys
import json
import threading
import time
from typing import List, Optional, Dict
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from .providers import Provider, PROVIDER_MAP
from .installer import is_installed, check_env_key

console = Console()


def _build_env(provider: Provider) -> dict:
    env = os.environ.copy()
    return env


def run_single(
    provider: Provider,
    task: Optional[str] = None,
    extra_args: str = "",
    interactive: bool = True,
) -> int:
    """Run a single provider CLI."""
    if not is_installed(provider):
        console.print(f"[red]✗ {provider.name} not installed. Run: aicli install {provider.id}[/red]")
        return 1

    key_status = check_env_key(provider)
    if key_status is None:
        console.print(f"[yellow]⚠ {provider.env_key} not set in environment[/yellow]")

    cmd_parts = [provider.run_cmd]
    if task:
        # Most CLIs accept task as positional arg or --prompt
        cmd_parts.append(f'"{task}"')
    if extra_args:
        cmd_parts.append(extra_args)

    cmd = " ".join(cmd_parts)
    console.print(Panel(f"[cyan]Running:[/cyan] {cmd}", title=f"[bold]{provider.name}[/bold]"))

    env = _build_env(provider)
    if interactive:
        result = subprocess.run(cmd, shell=True, env=env)
    else:
        result = subprocess.run(cmd, shell=True, env=env, capture_output=True, text=True)
        if result.stdout:
            console.print(result.stdout)
        if result.stderr:
            console.print(f"[red]{result.stderr}[/red]")

    return result.returncode


def _run_provider_thread(
    provider: Provider,
    task: str,
    results: Dict,
    extra_args: str = "",
):
    """Thread worker for parallel multi-agent run."""
    start = time.time()
    if not is_installed(provider):
        results[provider.id] = {
            "status": "not_installed",
            "output": "",
            "duration": 0,
        }
        return

    cmd_parts = [provider.run_cmd, f'"{task}"']
    if extra_args:
        cmd_parts.append(extra_args)
    cmd = " ".join(cmd_parts)

    env = _build_env(provider)
    try:
        result = subprocess.run(
            cmd, shell=True, env=env,
            capture_output=True, text=True, timeout=300
        )
        results[provider.id] = {
            "status": "ok" if result.returncode == 0 else "error",
            "output": result.stdout or result.stderr,
            "duration": round(time.time() - start, 2),
        }
    except subprocess.TimeoutExpired:
        results[provider.id] = {
            "status": "timeout",
            "output": "Timed out after 300s",
            "duration": 300,
        }


def run_parallel(
    providers: List[Provider],
    task: str,
    output_file: Optional[str] = None,
) -> Dict:
    """Run multiple providers in parallel threads and collect results."""
    results = {}
    threads = []

    console.print(Panel(
        f"[bold cyan]PARALLEL MULTI-AGENT RUN[/bold cyan]\n"
        f"Task: [italic]{task[:120]}[/italic]\n"
        f"Providers: {', '.join(p.name for p in providers)}",
        title="🚀 aicli-hub"
    ))

    for p in providers:
        t = threading.Thread(
            target=_run_provider_thread,
            args=(p, task, results),
            name=p.id
        )
        threads.append(t)
        t.start()
        console.print(f"  [dim]Started {p.name}...[/dim]")

    for t in threads:
        t.join()

    _print_parallel_results(results, providers)

    if output_file:
        with open(output_file, "w") as f:
            json.dump({
                "task": task,
                "timestamp": datetime.utcnow().isoformat(),
                "results": results,
            }, f, indent=2)
        console.print(f"\n[green]Results saved to {output_file}[/green]")

    return results


def _print_parallel_results(results: Dict, providers: List[Provider]):
    console.print("\n[bold]─── Results ───[/bold]")
    for p in providers:
        r = results.get(p.id, {})
        status = r.get("status", "unknown")
        duration = r.get("duration", 0)
        output = r.get("output", "")[:500]
        color = "green" if status == "ok" else "red" if status == "error" else "yellow"
        console.print(Panel(
            f"[{color}]Status: {status}[/{color}]  [dim]({duration}s)[/dim]\n\n{output}",
            title=f"[bold]{p.name}[/bold]"
        ))


def run_pipeline(
    provider_ids: List[str],
    task: str,
    output_file: Optional[str] = None,
) -> Dict:
    """
    Sequential pipeline: output of provider[n] feeds as context into provider[n+1].
    """
    results = {}
    current_context = task

    console.print(Panel(
        f"[bold magenta]SEQUENTIAL PIPELINE[/bold magenta]\n"
        f"Providers: {' → '.join(provider_ids)}",
        title="🔗 aicli-hub pipeline"
    ))

    for pid in provider_ids:
        provider = PROVIDER_MAP.get(pid)
        if not provider:
            console.print(f"[red]Unknown provider: {pid}[/red]")
            continue

        if not is_installed(provider):
            console.print(f"[yellow]Skipping {provider.name} (not installed)[/yellow]")
            continue

        console.print(f"\n[cyan]→ Step: {provider.name}[/cyan]")
        cmd = f'{provider.run_cmd} "{current_context}"'
        start = time.time()
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=300)
        duration = round(time.time() - start, 2)

        output = result.stdout or result.stderr
        results[pid] = {
            "status": "ok" if result.returncode == 0 else "error",
            "output": output,
            "duration": duration,
        }
        console.print(f"  [dim]{output[:300]}[/dim]")

        # feed output as context for next step
        if output.strip():
            current_context = f"Previous step ({provider.name}) output:\n{output}\n\nOriginal task: {task}"

    if output_file:
        with open(output_file, "w") as f:
            json.dump({
                "task": task,
                "pipeline": provider_ids,
                "timestamp": datetime.utcnow().isoformat(),
                "results": results,
            }, f, indent=2)
        console.print(f"\n[green]Pipeline results saved to {output_file}[/green]")

    return results
