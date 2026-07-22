"""Install / uninstall / check providers."""
import subprocess
import shutil
import sys
import os
from typing import Optional
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from .providers import Provider

console = Console()


def _run(cmd: str, capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, shell=True, capture_output=capture, text=True
    )


def is_installed(provider: Provider) -> bool:
    """Check if provider CLI binary exists in PATH."""
    binary = provider.run_cmd.split()[0]
    return shutil.which(binary) is not None


def install(provider: Provider, dry_run: bool = False) -> bool:
    """Install a provider CLI."""
    if is_installed(provider):
        console.print(f"[green]✓[/green] {provider.name} already installed")
        return True

    console.print(f"[cyan]→[/cyan] Installing {provider.name}...")
    console.print(f"  [dim]{provider.install_cmd}[/dim]")

    if dry_run:
        console.print("  [yellow][DRY RUN] skipped[/yellow]")
        return True

    # Special handling for curl installs (require confirmation)
    if provider.install_type == "curl":
        console.print(
            f"  [yellow]⚠ curl-bash install for {provider.name}. "
            "Pipe to bash requires trust. Proceed? [y/N][/yellow] ",
            end="",
        )
        answer = input()
        if answer.lower() != "y":
            console.print("  [red]Skipped.[/red]")
            return False

    result = _run(provider.install_cmd)
    if result.returncode == 0:
        console.print(f"  [green]✓ Installed {provider.name}[/green]")
        return True
    else:
        console.print(f"  [red]✗ Failed to install {provider.name}[/red]")
        return False


def uninstall(provider: Provider) -> bool:
    """Uninstall a provider CLI based on install type."""
    name_map = {
        "npm": f"npm uninstall -g {provider.install_cmd.split()[-1]}",
        "pip": f"pip uninstall -y {provider.install_cmd.split()[-1]}",
        "curl": None,
        "binary": None,
    }
    cmd = name_map.get(provider.install_type)
    if not cmd:
        console.print(f"[yellow]Manual uninstall needed for {provider.name}[/yellow]")
        return False
    console.print(f"[cyan]→[/cyan] Uninstalling {provider.name}...")
    result = _run(cmd)
    return result.returncode == 0


def check_env_key(provider: Provider) -> Optional[str]:
    """Return env key value if set, else None."""
    if not provider.env_key:
        return "N/A (no key required)"
    val = os.environ.get(provider.env_key, "")
    if val:
        masked = val[:4] + "****" + val[-4:] if len(val) > 8 else "****"
        return f"{provider.env_key}={masked}"
    return None


def install_all(providers, dry_run: bool = False):
    """Install all providers in list."""
    results = {}
    for p in providers:
        results[p.id] = install(p, dry_run=dry_run)
    return results
