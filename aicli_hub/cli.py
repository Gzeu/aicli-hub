"""Main CLI entrypoint using Click + Rich."""
import click
import os
import json
import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from .providers import PROVIDERS, PROVIDER_MAP, Provider
from .installer import install, uninstall, is_installed, check_env_key, install_all
from .runner import run_single, run_parallel, run_pipeline

console = Console()

LOGO = """
 ╔═══════════════════════════════════╗
 ║   aicli-hub  v1.0.0               ║
 ║   Universal AI CLI Manager        ║
 ║   github.com/Gzeu/aicli-hub       ║
 ╚═══════════════════════════════════╝
"""


@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """aicli-hub: Universal AI CLI Hub - manage & run all AI coding agents."""
    if ctx.invoked_subcommand is None:
        console.print(LOGO)
        console.print("Use [bold cyan]aicli --help[/bold cyan] to see all commands.")


# ─────────────────────── LIST ───────────────────────
@cli.command("list")
@click.option("--type", "ptype", default=None, help="Filter by type: vendor-first, multi-provider, local-first, framework")
@click.option("--oss", is_flag=True, default=False, help="Show only OSS providers")
@click.option("--installed", is_flag=True, default=False, help="Show only installed providers")
@click.option("--tags", default=None, help="Filter by tag (e.g. git, local, fast)")
def list_providers(ptype, oss, installed, tags):
    """List all supported AI CLI providers."""
    filtered = PROVIDERS

    if ptype:
        filtered = [p for p in filtered if p.type == ptype]
    if oss:
        filtered = [p for p in filtered if p.oss]
    if installed:
        filtered = [p for p in filtered if is_installed(p)]
    if tags:
        tag_list = [t.strip() for t in tags.split(",")]
        filtered = [p for p in filtered if any(t in p.tags for t in tag_list)]

    table = Table(
        title="AI CLI Providers",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("ID", style="bold yellow", width=14)
    table.add_column("Name", width=20)
    table.add_column("Type", width=16)
    table.add_column("OSS", justify="center", width=5)
    table.add_column("Installed", justify="center", width=9)
    table.add_column("Env Key", width=22)
    table.add_column("Tags", width=30)

    for p in filtered:
        inst = "[green]✓[/green]" if is_installed(p) else "[red]✗[/red]"
        oss_mark = "[green]✓[/green]" if p.oss else "[dim]–[/dim]"
        key = check_env_key(p) or f"[red]✗ {p.env_key}[/red]"
        table.add_row(
            p.id, p.name, p.type, oss_mark, inst, key,
            ", ".join(p.tags)
        )

    console.print(table)
    console.print(f"\n[dim]Total: {len(filtered)} providers[/dim]")


# ─────────────────────── INFO ───────────────────────
@cli.command("info")
@click.argument("provider_id")
def info(provider_id):
    """Show detailed info about a provider."""
    p = PROVIDER_MAP.get(provider_id)
    if not p:
        console.print(f"[red]Unknown provider: {provider_id}[/red]")
        sys.exit(1)

    inst_status = "[green]INSTALLED[/green]" if is_installed(p) else "[red]NOT INSTALLED[/red]"
    key_val = check_env_key(p) or f"[red]NOT SET ({p.env_key})[/red]"

    console.print(Panel(
        f"[bold]{p.name}[/bold]\n\n"
        f"[cyan]Type:[/cyan]        {p.type}\n"
        f"[cyan]Models:[/cyan]      {', '.join(p.models[:3])}{'...' if len(p.models) > 3 else ''}\n"
        f"[cyan]Free tier:[/cyan]   {p.free_tier}\n"
        f"[cyan]Pricing:[/cyan]     {p.pricing}\n"
        f"[cyan]Enterprise:[/cyan]  {'Yes' if p.enterprise else 'No'}\n"
        f"[cyan]OSS:[/cyan]         {'Yes - ' + p.license if p.oss else 'No - ' + p.license}\n"
        f"[cyan]Install:[/cyan]     {p.install_cmd}\n"
        f"[cyan]Run cmd:[/cyan]     {p.run_cmd}\n"
        f"[cyan]API Key:[/cyan]     {key_val}\n"
        f"[cyan]Status:[/cyan]      {inst_status}\n"
        f"[cyan]Tags:[/cyan]        {', '.join(p.tags)}\n\n"
        f"[dim]{p.description}[/dim]",
        title=f"[bold cyan]Provider Info: {p.id}[/bold cyan]"
    ))


# ─────────────────────── INSTALL ───────────────────────
@cli.command("install")
@click.argument("provider_id", required=False)
@click.option("--all", "install_all_flag", is_flag=True, default=False, help="Install all providers")
@click.option("--dry-run", is_flag=True, default=False)
@click.option("--type", "ptype", default=None, help="Install all of a given type")
def install_cmd(provider_id, install_all_flag, dry_run, ptype):
    """Install a provider CLI. Use --all to install everything."""
    if install_all_flag or ptype:
        targets = PROVIDERS if install_all_flag else [p for p in PROVIDERS if p.type == ptype]
        if not targets:
            console.print("[red]No matching providers.[/red]")
            return
        install_all(targets, dry_run=dry_run)
    elif provider_id:
        p = PROVIDER_MAP.get(provider_id)
        if not p:
            console.print(f"[red]Unknown provider: {provider_id}[/red]")
            sys.exit(1)
        install(p, dry_run=dry_run)
    else:
        console.print("Provide a provider_id or use --all. Run [cyan]aicli list[/cyan] to see providers.")


# ─────────────────────── UNINSTALL ───────────────────────
@cli.command("uninstall")
@click.argument("provider_id")
def uninstall_cmd(provider_id):
    """Uninstall a provider CLI."""
    p = PROVIDER_MAP.get(provider_id)
    if not p:
        console.print(f"[red]Unknown provider: {provider_id}[/red]")
        sys.exit(1)
    ok = uninstall(p)
    if ok:
        console.print(f"[green]✓ Uninstalled {p.name}[/green]")


# ─────────────────────── STATUS ───────────────────────
@cli.command("status")
def status():
    """Check install + API key status for all providers."""
    table = Table(title="Provider Status", box=box.SIMPLE_HEAVY, header_style="bold magenta")
    table.add_column("Provider", width=22)
    table.add_column("Installed", justify="center", width=10)
    table.add_column("API Key", width=30)
    table.add_column("Ready", justify="center", width=7)

    for p in PROVIDERS:
        inst = is_installed(p)
        key = check_env_key(p)
        ready = inst and (key is not None or p.env_key is None)
        table.add_row(
            p.name,
            "[green]✓[/green]" if inst else "[red]✗[/red]",
            key or f"[red]✗ {p.env_key} not set[/red]",
            "[green]✓[/green]" if ready else "[red]✗[/red]",
        )

    console.print(table)


# ─────────────────────── RUN ───────────────────────
@cli.command("run")
@click.argument("provider_id")
@click.option("--task", "-t", default=None, help="Task/prompt to pass to agent")
@click.option("--args", default="", help="Extra args to pass to CLI")
@click.option("--no-interactive", is_flag=True, default=False)
def run_cmd(provider_id, task, args, no_interactive):
    """Run a single AI provider CLI."""
    p = PROVIDER_MAP.get(provider_id)
    if not p:
        console.print(f"[red]Unknown provider: {provider_id}[/red]")
        sys.exit(1)
    code = run_single(p, task=task, extra_args=args, interactive=not no_interactive)
    sys.exit(code)


# ─────────────────────── MULTI ───────────────────────
@cli.command("multi")
@click.argument("provider_ids", nargs=-1, required=True)
@click.option("--task", "-t", required=True, help="Task/prompt for all agents")
@click.option("--output", "-o", default=None, help="Save JSON results to file")
@click.option("--pipeline", is_flag=True, default=False, help="Sequential pipeline mode (output feeds next)")
def multi_cmd(provider_ids, task, output, pipeline):
    """
    Run multiple providers in PARALLEL or PIPELINE mode.

    Examples:

      aicli multi claude aider opencode --task "Refactor this module"

      aicli multi claude codex gemini --task "Review this PR" --pipeline

      aicli multi --task "Write tests" claude aider --output results.json
    """
    providers = []
    for pid in provider_ids:
        p = PROVIDER_MAP.get(pid)
        if not p:
            console.print(f"[yellow]Warning: unknown provider '{pid}', skipping[/yellow]")
            continue
        providers.append(p)

    if not providers:
        console.print("[red]No valid providers found.[/red]")
        sys.exit(1)

    if pipeline:
        run_pipeline([p.id for p in providers], task, output_file=output)
    else:
        run_parallel(providers, task, output_file=output)


# ─────────────────────── KEYS ───────────────────────
@cli.command("keys")
@click.option("--set", "set_key", default=None, help="provider_id=KEY_VALUE to set env var")
@click.option("--export", "export_shell", is_flag=True, default=False, help="Print export commands for shell")
def keys_cmd(set_key, export_shell):
    """Manage API keys for providers."""
    if set_key:
        if "=" not in set_key:
            console.print("[red]Format: --set provider_id=YOUR_KEY[/red]")
            return
        pid, val = set_key.split("=", 1)
        p = PROVIDER_MAP.get(pid)
        if not p or not p.env_key:
            console.print(f"[red]Unknown provider or no key needed: {pid}[/red]")
            return
        os.environ[p.env_key] = val
        console.print(f"[green]Set {p.env_key} for this session. Add to ~/.bashrc or ~/.zshrc to persist.[/green]")
        console.print(f"  export {p.env_key}={val[:4]}****")
        return

    if export_shell:
        console.print("# Add these exports to your shell profile:")
        for p in PROVIDERS:
            if p.env_key and not os.environ.get(p.env_key):
                console.print(f"export {p.env_key}=\"YOUR_{p.env_key_}\"")  
        return

    table = Table(title="API Keys Status", box=box.SIMPLE)
    table.add_column("Provider", width=22)
    table.add_column("Env Var", width=22)
    table.add_column("Status", width=20)

    for p in PROVIDERS:
        if not p.env_key:
            continue
        val = os.environ.get(p.env_key)
        if val:
            masked = val[:4] + "****" + val[-4:] if len(val) > 8 else "[SET]"
            status = f"[green]{masked}[/green]"
        else:
            status = "[red]NOT SET[/red]"
        table.add_row(p.name, p.env_key, status)

    console.print(table)


# ─────────────────────── SEARCH ───────────────────────
@cli.command("search")
@click.argument("query")
def search_cmd(query):
    """Search providers by name, tag, model, or description."""
    q = query.lower()
    matches = [
        p for p in PROVIDERS
        if q in p.name.lower()
        or q in p.description.lower()
        or any(q in t for t in p.tags)
        or any(q in m.lower() for m in p.models)
    ]
    if not matches:
        console.print(f"[yellow]No providers found matching: {query}[/yellow]")
        return
    console.print(f"[bold]Found {len(matches)} providers matching '{query}':[/bold]")
    for p in matches:
        inst = "[green]✓[/green]" if is_installed(p) else "[dim]✗[/dim]"
        console.print(f"  {inst} [bold yellow]{p.id}[/bold yellow] - {p.name} ({p.type}) [{', '.join(p.tags)}]")


# ─────────────────────── COMPARE ───────────────────────
@cli.command("compare")
@click.argument("provider_ids", nargs=-1, required=True)
def compare_cmd(provider_ids):
    """Compare multiple providers side by side."""
    providers = [PROVIDER_MAP[pid] for pid in provider_ids if pid in PROVIDER_MAP]
    if len(providers) < 2:
        console.print("[red]Provide at least 2 valid provider IDs.[/red]")
        return

    table = Table(title="Provider Comparison", box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Attribute", style="bold", width=18)
    for p in providers:
        table.add_column(p.name, width=22)

    attrs = [
        ("Type", lambda p: p.type),
        ("Models", lambda p: p.models[0][:30] + "..." if len(p.models) > 1 else p.models[0][:30]),
        ("Free Tier", lambda p: p.free_tier[:35]),
        ("Pricing", lambda p: p.pricing[:40]),
        ("Enterprise", lambda p: "Yes" if p.enterprise else "No"),
        ("OSS", lambda p: "Yes" if p.oss else "No"),
        ("License", lambda p: p.license[:25]),
        ("Install", lambda p: p.install_cmd[:40]),
        ("Run Cmd", lambda p: p.run_cmd),
        ("Installed", lambda p: "✓" if is_installed(p) else "✗"),
    ]

    for label, fn in attrs:
        row = [label] + [fn(p) for p in providers]
        table.add_row(*row)

    console.print(table)


# ─────────────────────── TASK ───────────────────────
@cli.command("task")
@click.option("--task", "-t", required=True, help="Complex task description")
@click.option("--strategy", type=click.Choice(["best", "oss", "free", "local", "all"]), default="best", help="Provider selection strategy")
@click.option("--pipeline", is_flag=True, default=False)
@click.option("--output", "-o", default="task_results.json")
def task_cmd(task, strategy, pipeline, output):
    """
    Smart task runner: auto-selects providers based on strategy.

    Strategies:
      best   - top 3 installed capable providers
      oss    - only OSS providers
      free   - providers with free tier
      local  - local-first only
      all    - all installed providers
    """
    installed = [p for p in PROVIDERS if is_installed(p)]

    if not installed:
        console.print("[red]No providers installed. Run: aicli install --all[/red]")
        return

    if strategy == "best":
        preferred_ids = ["claude", "codex", "opencode", "aider", "gemini"]
        targets = [p for p in installed if p.id in preferred_ids][:3] or installed[:3]
    elif strategy == "oss":
        targets = [p for p in installed if p.oss]
    elif strategy == "free":
        targets = [p for p in installed if "free" in p.free_tier.lower()]
    elif strategy == "local":
        targets = [p for p in installed if p.type == "local-first"]
    else:
        targets = installed

    if not targets:
        console.print(f"[yellow]No installed providers match strategy '{strategy}'[/yellow]")
        return

    console.print(f"[bold]Strategy:[/bold] {strategy} → {[p.id for p in targets]}")

    if pipeline:
        run_pipeline([p.id for p in targets], task, output_file=output)
    else:
        run_parallel(targets, task, output_file=output)


def main():
    cli()


if __name__ == "__main__":
    main()
