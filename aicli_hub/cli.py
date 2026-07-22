"""Main CLI entrypoint using Click + Rich."""
import click
import os
import json
import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from .providers import PROVIDERS, PROVIDER_MAP
from .installer import install, uninstall, is_installed, check_env_key, install_all
from .runner import run_single, run_parallel, run_pipeline
from .profiles import list_profiles, get_profile, create_profile, delete_profile
from .config import load_config, set_value, reset as reset_config, save_api_key
from .utils import estimate_cost, print_run_summary
import time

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


# ─────────────────────────── LIST ───────────────────────────
@cli.command("list")
@click.option("--type", "ptype", default=None, help="vendor-first | multi-provider | local-first | framework")
@click.option("--oss", is_flag=True, default=False, help="Only OSS providers")
@click.option("--installed", is_flag=True, default=False, help="Only installed providers")
@click.option("--tags", default=None, help="Filter by tag (e.g. git,local,fast)")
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

    table = Table(title="AI CLI Providers", box=box.ROUNDED, header_style="bold cyan")
    table.add_column("ID", style="bold yellow", width=14)
    table.add_column("Name", width=20)
    table.add_column("Type", width=16)
    table.add_column("OSS", justify="center", width=5)
    table.add_column("Ent.", justify="center", width=5)
    table.add_column("Inst.", justify="center", width=6)
    table.add_column("Env Key", width=22)
    table.add_column("Tags", width=30)

    for p in filtered:
        inst = "[green]✓[/green]" if is_installed(p) else "[red]✗[/red]"
        oss_mark = "[green]✓[/green]" if p.oss else "[dim]–[/dim]"
        ent_mark = "[cyan]✓[/cyan]" if p.enterprise else "[dim]–[/dim]"
        key = check_env_key(p) or f"[red]✗ {p.env_key}[/red]"
        table.add_row(p.id, p.name, p.type, oss_mark, ent_mark, inst, key, ", ".join(p.tags))

    console.print(table)
    console.print(f"\n[dim]Showing {len(filtered)} of {len(PROVIDERS)} providers[/dim]")


# ─────────────────────────── INFO ───────────────────────────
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
        f"[cyan]OSS:[/cyan]         {'Yes — ' + p.license if p.oss else 'No — ' + p.license}\n"
        f"[cyan]Install:[/cyan]     {p.install_cmd}\n"
        f"[cyan]Run cmd:[/cyan]     {p.run_cmd}\n"
        f"[cyan]API Key:[/cyan]     {key_val}\n"
        f"[cyan]Status:[/cyan]      {inst_status}\n"
        f"[cyan]Cost est:[/cyan]    {estimate_cost(p.id)}\n"
        f"[cyan]Tags:[/cyan]        {', '.join(p.tags)}\n\n"
        f"[dim]{p.description}[/dim]",
        title=f"[bold cyan]Provider Info: {p.id}[/bold cyan]"
    ))


# ─────────────────────────── INSTALL ───────────────────────────
@cli.command("install")
@click.argument("provider_id", required=False)
@click.option("--all", "install_all_flag", is_flag=True, default=False)
@click.option("--dry-run", is_flag=True, default=False)
@click.option("--type", "ptype", default=None)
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
        console.print("Provide a provider_id or --all. Run [cyan]aicli list[/cyan].")


# ─────────────────────────── UNINSTALL ───────────────────────────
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


# ─────────────────────────── STATUS ───────────────────────────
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


# ─────────────────────────── RUN ───────────────────────────
@cli.command("run")
@click.argument("provider_id")
@click.option("--task", "-t", default=None, help="Task/prompt")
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


# ─────────────────────────── MULTI ───────────────────────────
@cli.command("multi")
@click.argument("provider_ids", nargs=-1, required=True)
@click.option("--task", "-t", required=True, help="Task/prompt for all agents")
@click.option("--output", "-o", default=None, help="Save JSON results to file")
@click.option("--pipeline", is_flag=True, default=False, help="Sequential pipeline mode")
def multi_cmd(provider_ids, task, output, pipeline):
    """
    Run multiple providers in PARALLEL or PIPELINE mode.

    Examples:

      aicli multi claude aider opencode --task "Refactor this module"

      aicli multi claude codex gemini --task "Review PR" --pipeline
    """
    providers = []
    for pid in provider_ids:
        p = PROVIDER_MAP.get(pid)
        if not p:
            console.print(f"[yellow]Warning: unknown provider '{pid}', skipping[/yellow]")
            continue
        providers.append(p)
    if not providers:
        console.print("[red]No valid providers.[/red]")
        sys.exit(1)
    start = time.time()
    if pipeline:
        results = run_pipeline([p.id for p in providers], task, output_file=output)
    else:
        results = run_parallel(providers, task, output_file=output)
    print_run_summary(results, start)


# ─────────────────────────── TASK ───────────────────────────
@cli.command("task")
@click.option("--task", "-t", required=True)
@click.option("--strategy", type=click.Choice(["best", "oss", "free", "local", "all"]), default="best")
@click.option("--pipeline", is_flag=True, default=False)
@click.option("--output", "-o", default="task_results.json")
def task_cmd(task, strategy, pipeline, output):
    """
    Smart task runner: auto-selects providers based on strategy.

    Strategies: best | oss | free | local | all
    """
    installed = [p for p in PROVIDERS if is_installed(p)]
    if not installed:
        console.print("[red]No providers installed. Run: aicli install --all[/red]")
        return
    if strategy == "best":
        preferred = ["claude", "codex", "opencode", "aider", "gemini"]
        targets = [p for p in installed if p.id in preferred][:3] or installed[:3]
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
    start = time.time()
    if pipeline:
        results = run_pipeline([p.id for p in targets], task, output_file=output)
    else:
        results = run_parallel(targets, task, output_file=output)
    print_run_summary(results, start)


# ─────────────────────────── PROFILE ───────────────────────────
@cli.command("profile")
@click.argument("action", type=click.Choice(["list", "run", "create", "delete"]))
@click.argument("name", required=False)
@click.option("--task", "-t", default=None)
@click.option("--providers", default=None, help="Comma-separated provider IDs (for create)")
@click.option("--mode", type=click.Choice(["parallel", "pipeline"]), default="parallel")
@click.option("--description", default="")
@click.option("--output", "-o", default=None)
def profile_cmd(action, name, task, providers, mode, description, output):
    """
    Manage and run named provider profiles/presets.

    \b
    Examples:
      aicli profile list
      aicli profile run trading --task "Optimize execution logic"
      aicli profile create mystack --providers claude,aider --mode pipeline
      aicli profile delete mystack
    """
    if action == "list":
        profiles = list_profiles()
        table = Table(title="Saved Profiles", box=box.ROUNDED, header_style="bold cyan")
        table.add_column("Name", style="bold yellow", width=16)
        table.add_column("Mode", width=10)
        table.add_column("Providers", width=35)
        table.add_column("Description", width=40)
        for pname, data in profiles.items():
            table.add_row(
                pname, data["mode"],
                ", ".join(data["providers"]),
                data.get("description", "")
            )
        console.print(table)
        return

    if not name:
        console.print("[red]Profile name required.[/red]")
        return

    if action == "create":
        if not providers:
            console.print("[red]--providers required for create[/red]")
            return
        pid_list = [p.strip() for p in providers.split(",")]
        profile = create_profile(name, pid_list, mode=mode, description=description)
        console.print(f"[green]✓ Profile '{name}' created: {profile}[/green]")

    elif action == "delete":
        ok = delete_profile(name)
        if ok:
            console.print(f"[green]✓ Deleted profile '{name}'[/green]")
        else:
            console.print(f"[red]Profile not found: {name}[/red]")

    elif action == "run":
        if not task:
            console.print("[red]--task required for run[/red]")
            return
        profile = get_profile(name)
        if not profile:
            console.print(f"[red]Profile not found: {name}[/red]")
            return
        prov_list = [PROVIDER_MAP[i] for i in profile["providers"] if i in PROVIDER_MAP]
        if not prov_list:
            console.print("[red]No valid providers in profile.[/red]")
            return
        start = time.time()
        if profile["mode"] == "pipeline":
            results = run_pipeline([p.id for p in prov_list], task, output_file=output)
        else:
            results = run_parallel(prov_list, task, output_file=output)
        print_run_summary(results, start)


# ─────────────────────────── KEYS ───────────────────────────
@cli.command("keys")
@click.option("--set", "set_key", default=None, help="provider_id=KEY_VALUE")
@click.option("--save", "save_key", default=None, help="provider_id=KEY_VALUE (persist to ~/.aicli/config.json)")
@click.option("--export", "export_shell", is_flag=True, default=False, help="Print shell export commands")
def keys_cmd(set_key, save_key, export_shell):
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
        console.print(f"[green]✓ Set {p.env_key} for this session.[/green]")
        console.print(f"  [dim]To persist: export {p.env_key}={val[:4]}**** >> ~/.bashrc[/dim]")
        return

    if save_key:
        if "=" not in save_key:
            console.print("[red]Format: --save provider_id=YOUR_KEY[/red]")
            return
        pid, val = save_key.split("=", 1)
        p = PROVIDER_MAP.get(pid)
        if not p or not p.env_key:
            console.print(f"[red]Unknown provider or no key needed: {pid}[/red]")
            return
        save_api_key(p.env_key, val)
        console.print(f"[green]✓ Saved {p.env_key} to ~/.aicli/config.json[/green]")
        return

    if export_shell:
        console.print("# Add to ~/.bashrc or ~/.zshrc:")
        for p in PROVIDERS:
            if p.env_key and not os.environ.get(p.env_key):
                console.print(f"export {p.env_key}=\"YOUR_{p.env_key}\"")
        return

    table = Table(title="API Keys Status", box=box.SIMPLE)
    table.add_column("Provider", width=22)
    table.add_column("Env Var", width=22)
    table.add_column("Status", width=24)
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
    console.print("\n[dim]Use --save provider_id=KEY to persist, --export to print shell exports[/dim]")


# ─────────────────────────── SEARCH ───────────────────────────
@cli.command("search")
@click.argument("query")
def search_cmd(query):
    """Search providers by name, tag, model or description."""
    q = query.lower()
    matches = [
        p for p in PROVIDERS
        if q in p.name.lower()
        or q in p.description.lower()
        or any(q in t for t in p.tags)
        or any(q in m.lower() for m in p.models)
    ]
    if not matches:
        console.print(f"[yellow]No providers found for: {query}[/yellow]")
        return
    console.print(f"[bold]Found {len(matches)} provider(s) for '[cyan]{query}[/cyan]':[/bold]\n")
    for p in matches:
        inst = "[green]✓[/green]" if is_installed(p) else "[dim]✗[/dim]"
        cost = estimate_cost(p.id)
        console.print(
            f"  {inst} [bold yellow]{p.id:<14}[/bold yellow] {p.name:<22} "
            f"({p.type})  [dim]{', '.join(p.tags)}[/dim]\n"
            f"    [dim]{p.description}[/dim]\n"
            f"    [dim]Cost: {cost}[/dim]"
        )


# ─────────────────────────── COMPARE ───────────────────────────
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
        ("Models", lambda p: p.models[0][:28] + "…" if len(p.models[0]) > 28 else p.models[0]),
        ("Free Tier", lambda p: p.free_tier[:35]),
        ("Pricing", lambda p: p.pricing[:38]),
        ("Enterprise", lambda p: "Yes" if p.enterprise else "No"),
        ("OSS", lambda p: "Yes" if p.oss else "No"),
        ("License", lambda p: p.license[:22]),
        ("Install", lambda p: p.install_cmd[:38]),
        ("Run Cmd", lambda p: p.run_cmd),
        ("Cost est.", lambda p: estimate_cost(p.id, 10000)),
        ("Installed", lambda p: "✓" if is_installed(p) else "✗"),
    ]
    for label, fn in attrs:
        row = [label] + [fn(p) for p in providers]
        table.add_row(*row)
    console.print(table)


# ─────────────────────────── CONFIG ───────────────────────────
@cli.command("config")
@click.argument("action", type=click.Choice(["show", "set", "reset"]), default="show", required=False)
@click.argument("key", required=False)
@click.argument("value", required=False)
def config_cmd(action, key, value):
    """
    Manage persistent config (~/.aicli/config.json).

    \b
    Examples:
      aicli config show
      aicli config set default_strategy oss
      aicli config set timeout_seconds 600
      aicli config reset
    """
    if action == "show":
        cfg = load_config()
        display_cfg = {k: v for k, v in cfg.items() if k != "api_keys"}
        console.print(Panel(
            json.dumps(display_cfg, indent=2),
            title="[cyan]~/.aicli/config.json[/cyan]"
        ))
    elif action == "set":
        if not key or not value:
            console.print("[red]Usage: aicli config set <key> <value>[/red]")
            return
        # Try to cast to int/bool
        if value.isdigit():
            value = int(value)
        elif value.lower() in ("true", "false"):
            value = value.lower() == "true"
        set_value(key, value)
        console.print(f"[green]✓ Set {key} = {value}[/green]")
    elif action == "reset":
        reset_config()
        console.print("[green]✓ Config reset to defaults[/green]")


# ─────────────────────────── MENU (TUI) ───────────────────────────
@cli.command("menu")
def menu_cmd():
    """Launch interactive TUI menu."""
    from .tui import run_tui
    run_tui()


# ─────────────────────────── COST ───────────────────────────
@cli.command("cost")
@click.argument("provider_id", required=False)
@click.option("--tokens", default=10000, type=int, help="Approximate token count")
def cost_cmd(provider_id, tokens):
    """Estimate API cost for provider(s)."""
    targets = [PROVIDER_MAP[provider_id]] if provider_id and provider_id in PROVIDER_MAP else PROVIDERS
    table = Table(title=f"Cost estimate for {tokens:,} input tokens", box=box.SIMPLE)
    table.add_column("Provider", width=22)
    table.add_column("Type", width=16)
    table.add_column("Estimate", width=36)
    for p in targets:
        table.add_row(p.name, p.type, estimate_cost(p.id, tokens))
    console.print(table)


def main():
    cli()


if __name__ == "__main__":
    main()
