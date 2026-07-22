"""Interactive TUI menu using Rich (no external TUI framework needed)."""
import sys
from typing import List, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import box
from .providers import PROVIDERS, PROVIDER_MAP
from .installer import is_installed, install
from .runner import run_single, run_parallel, run_pipeline
from .profiles import list_profiles, get_profile
from .utils import estimate_cost

console = Console()


def clear():
    console.clear()


def print_header():
    console.print(Panel(
        "[bold cyan]aicli-hub[/bold cyan]  [dim]v1.0.0 — Universal AI CLI Manager[/dim]\n"
        "[dim]github.com/Gzeu/aicli-hub[/dim]",
        box=box.DOUBLE,
        expand=False,
    ))


def main_menu() -> str:
    console.print("\n[bold]Main Menu[/bold]")
    options = [
        ("1", "List providers"),
        ("2", "Provider info / compare"),
        ("3", "Install / uninstall"),
        ("4", "Run single provider"),
        ("5", "Multi-agent run (parallel)"),
        ("6", "Pipeline run (sequential)"),
        ("7", "Run from profile"),
        ("8", "API keys manager"),
        ("9", "Config settings"),
        ("q", "Quit"),
    ]
    for key, label in options:
        console.print(f"  [bold yellow]{key}[/bold yellow]  {label}")
    return Prompt.ask("\nChoice", choices=[o[0] for o in options], default="1")


def menu_list_providers():
    clear()
    print_header()
    table = Table(title="All Providers", box=box.ROUNDED, header_style="bold cyan")
    table.add_column("ID", style="bold yellow", width=14)
    table.add_column("Name", width=22)
    table.add_column("Type", width=16)
    table.add_column("OSS", justify="center", width=5)
    table.add_column("✓", justify="center", width=4)
    table.add_column("Tags", width=32)
    for p in PROVIDERS:
        oss = "[green]✓[/green]" if p.oss else "[dim]–[/dim]"
        inst = "[green]✓[/green]" if is_installed(p) else "[red]✗[/red]"
        table.add_row(p.id, p.name, p.type, oss, inst, ", ".join(p.tags))
    console.print(table)
    Prompt.ask("\nPress Enter to continue", default="")


def menu_info_compare():
    clear()
    print_header()
    console.print("[bold]Provider IDs:[/bold] " + ", ".join(f"[yellow]{p.id}[/yellow]" for p in PROVIDERS))
    choice = Prompt.ask("\nEnter provider ID(s) separated by space (1 = info, 2+ = compare)")
    ids = choice.strip().split()
    if not ids:
        return
    from .cli import info, compare_cmd
    if len(ids) == 1:
        p = PROVIDER_MAP.get(ids[0])
        if p:
            from .installer import is_installed, check_env_key
            inst_status = "[green]INSTALLED[/green]" if is_installed(p) else "[red]NOT INSTALLED[/red]"
            key_val = check_env_key(p) or f"[red]NOT SET ({p.env_key})[/red]"
            console.print(Panel(
                f"[bold]{p.name}[/bold]\n"
                f"[cyan]Type:[/cyan]     {p.type}\n"
                f"[cyan]Models:[/cyan]   {', '.join(p.models[:3])}\n"
                f"[cyan]Free:[/cyan]     {p.free_tier}\n"
                f"[cyan]Pricing:[/cyan]  {p.pricing}\n"
                f"[cyan]OSS:[/cyan]      {'Yes - ' + p.license if p.oss else 'No - ' + p.license}\n"
                f"[cyan]Install:[/cyan]  {p.install_cmd}\n"
                f"[cyan]Key:[/cyan]      {key_val}\n"
                f"[cyan]Status:[/cyan]   {inst_status}\n"
                f"[cyan]Tags:[/cyan]     {', '.join(p.tags)}\n"
                f"[cyan]Cost est:[/cyan] {estimate_cost(p.id)}\n\n"
                f"[dim]{p.description}[/dim]",
                title=f"[cyan]{p.id}[/cyan]"
            ))
    Prompt.ask("\nPress Enter to continue", default="")


def menu_install():
    clear()
    print_header()
    not_installed = [p for p in PROVIDERS if not is_installed(p)]
    if not not_installed:
        console.print("[green]All providers already installed![/green]")
        Prompt.ask("Press Enter", default="")
        return
    console.print("[bold]Not installed:[/bold]")
    for p in not_installed:
        console.print(f"  [yellow]{p.id}[/yellow]  {p.name}  [dim]{p.install_cmd}[/dim]")
    choice = Prompt.ask("\nEnter provider ID to install, or 'all' for all", default="")
    if not choice:
        return
    if choice.strip() == "all":
        for p in not_installed:
            install(p)
    else:
        p = PROVIDER_MAP.get(choice.strip())
        if p:
            install(p)
        else:
            console.print(f"[red]Unknown: {choice}[/red]")
    Prompt.ask("\nPress Enter to continue", default="")


def menu_run_single():
    clear()
    print_header()
    installed = [p for p in PROVIDERS if is_installed(p)]
    if not installed:
        console.print("[red]No providers installed.[/red]")
        Prompt.ask("Press Enter", default="")
        return
    console.print("[bold]Installed:[/bold] " + ", ".join(f"[green]{p.id}[/green]" for p in installed))
    pid = Prompt.ask("Provider ID")
    p = PROVIDER_MAP.get(pid.strip())
    if not p:
        console.print("[red]Unknown provider[/red]")
        Prompt.ask("Press Enter", default="")
        return
    task = Prompt.ask("Task (leave empty for interactive mode)", default="")
    run_single(p, task=task or None, interactive=not task)
    Prompt.ask("\nPress Enter to continue", default="")


def menu_multi(pipeline: bool = False):
    clear()
    print_header()
    installed = [p for p in PROVIDERS if is_installed(p)]
    if not installed:
        console.print("[red]No providers installed.[/red]")
        Prompt.ask("Press Enter", default="")
        return
    console.print("[bold]Installed:[/bold] " + ", ".join(f"[green]{p.id}[/green]" for p in installed))
    ids_input = Prompt.ask("Provider IDs (space separated)")
    providers = [PROVIDER_MAP[i] for i in ids_input.strip().split() if i in PROVIDER_MAP]
    if not providers:
        console.print("[red]No valid providers.[/red]")
        Prompt.ask("Press Enter", default="")
        return
    task = Prompt.ask("Task")
    out = Prompt.ask("Output JSON file (Enter to skip)", default="")
    if pipeline:
        run_pipeline([p.id for p in providers], task, output_file=out or None)
    else:
        run_parallel(providers, task, output_file=out or None)
    Prompt.ask("\nPress Enter to continue", default="")


def menu_profile():
    clear()
    print_header()
    profiles = list_profiles()
    console.print("[bold]Saved profiles:[/bold]")
    for name, data in profiles.items():
        mode_color = "magenta" if data["mode"] == "pipeline" else "cyan"
        console.print(
            f"  [bold yellow]{name}[/bold yellow]  [{mode_color}]{data['mode']}[/{mode_color}]  "
            f"[dim]{data['description']}[/dim]\n"
            f"    providers: {', '.join(data['providers'])}"
        )
    choice = Prompt.ask("\nProfile name to run (Enter to cancel)", default="")
    if not choice:
        return
    profile = get_profile(choice.strip())
    if not profile:
        console.print(f"[red]Profile not found: {choice}[/red]")
        Prompt.ask("Press Enter", default="")
        return
    task = Prompt.ask("Task")
    providers = [PROVIDER_MAP[i] for i in profile["providers"] if i in PROVIDER_MAP]
    out = Prompt.ask("Output JSON file (Enter to skip)", default="")
    if profile["mode"] == "pipeline":
        run_pipeline([p.id for p in providers], task, output_file=out or None)
    else:
        run_parallel(providers, task, output_file=out or None)
    Prompt.ask("\nPress Enter to continue", default="")


def menu_keys():
    clear()
    print_header()
    import os
    from .providers import PROVIDERS
    console.print("[bold]API Keys Status:[/bold]\n")
    for p in PROVIDERS:
        if not p.env_key:
            continue
        val = os.environ.get(p.env_key)
        status = f"[green]{val[:4]}****[/green]" if val else "[red]NOT SET[/red]"
        console.print(f"  [yellow]{p.id:<14}[/yellow] {p.env_key:<28} {status}")
    console.print("\n[dim]To set: export KEY=value in shell, or use 'aicli keys --set provider_id=KEY'[/dim]")
    Prompt.ask("\nPress Enter to continue", default="")


def menu_config():
    clear()
    print_header()
    from .config import load_config, set_value
    import json
    cfg = load_config()
    console.print("[bold]Current config (~/.aicli/config.json):[/bold]\n")
    # Print without api_keys for security
    display_cfg = {k: v for k, v in cfg.items() if k != "api_keys"}
    console.print(json.dumps(display_cfg, indent=2))
    console.print("\n[dim]Edit with: aicli config set <key> <value>[/dim]")
    Prompt.ask("\nPress Enter to continue", default="")


def run_tui():
    """Main TUI loop."""
    while True:
        clear()
        print_header()
        choice = main_menu()
        if choice == "q":
            console.print("[dim]Bye![/dim]")
            sys.exit(0)
        elif choice == "1":
            menu_list_providers()
        elif choice == "2":
            menu_info_compare()
        elif choice == "3":
            menu_install()
        elif choice == "4":
            menu_run_single()
        elif choice == "5":
            menu_multi(pipeline=False)
        elif choice == "6":
            menu_multi(pipeline=True)
        elif choice == "7":
            menu_profile()
        elif choice == "8":
            menu_keys()
        elif choice == "9":
            menu_config()
