# aicli-hub

> Universal AI CLI Hub — install, manage and orchestrate **all major AI coding agents** from a single CLI.

[![GitHub](https://img.shields.io/badge/github-Gzeu%2Faicli--hub-blue)](https://github.com/Gzeu/aicli-hub)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#)

## Supported Providers (16+)

| ID | Name | Type | OSS | Free Tier |
|---|---|---|---|---|
| `claude` | Claude Code | vendor-first | ✗ | mic / credit |
| `codex` | Codex CLI | vendor-first | ✗ | trial |
| `gemini` | Gemini CLI | vendor-first | ✓ | 1000 req/zi |
| `copilot` | GitHub Copilot CLI | vendor-first | ✗ | trial |
| `amazonq` | Amazon Q Dev CLI | vendor-first | ✗ | limitat |
| `qwen` | Qwen Code CLI | vendor-first | partial | limitat |
| `grok` | Grok Build CLI | vendor-first | ✗ | promotional |
| `opencode` | OpenCode | multi-provider | ✓ MIT | via provideri |
| `aider` | Aider | multi-provider | ✓ Apache | via provideri |
| `kilo` | Kilo Code CLI | multi-provider | partial | nu |
| `goose` | Goose | multi-provider | ✓ Apache | via provideri |
| `cline` | Cline | multi-provider | ✓ MIT | via provideri |
| `openhands` | OpenHands | multi-provider | ✓ MIT | via provideri |
| `agent-cli` | Agent-CLI (local) | local-first | ✓ MIT | gratuit local |
| `ai-cli` | ai-cli | multi-provider | ✓ OSS | via gateway |
| `agentforge` | AgentForge CLI | framework | ✓ OSS | scaffolder |

## Install aicli-hub

```bash
pip install aicli-hub
# sau din sursa:
git clone https://github.com/Gzeu/aicli-hub
cd aicli-hub && pip install -e .
```

## Commands

```
aicli list                         # listează toți providerii
aicli list --oss                   # doar OSS
aicli list --installed             # doar instalați
aicli list --tags git,local        # filtrează după tag

aicli info <id>                    # detalii provider
aicli compare claude aider opencode # comparare side-by-side
aicli search git                   # caută după cuvânt cheie

aicli status                       # status install + API keys
aicli keys                         # status API keys
aicli keys --set gemini=AIzaSy...  # setează key în sesiune

aicli install <id>                 # instalează un provider
aicli install --all                # instalează tot
aicli install --all --dry-run      # preview fără execuție
aicli install --type multi-provider
aicli uninstall <id>

aicli run <id>                     # rulează interactiv
aicli run <id> --task "Refactor X" # cu task predefinit
aicli run <id> --task "..." --no-interactive  # batch

# MULTI-AGENT PARALEL
aicli multi claude aider opencode --task "Write tests for auth.py"
aicli multi claude codex gemini --task "Review PR #42" --output results.json

# PIPELINE SECVENTIAL (output alimentează nextul)
aicli multi claude aider --task "Refactor + add types" --pipeline

# TASK SMART (auto-selectează provideri)
aicli task --task "Implement trading strategy backtest" --strategy best
aicli task --task "Fix memory leak" --strategy oss
aicli task --task "..." --strategy free --output out.json
```

## Multi-Agent Workflows

### Parallel (default)
Toți agenții primesc același task simultan. Rezultatele sunt colectate și salvate în JSON.

```bash
aicli multi claude codex gemini --task "Optimize this trading function" -o compare.json
```

### Pipeline (secvențial)
Outputul agentului N devine contextul pentru agentul N+1. Ideal pentru: plan → implement → review.

```bash
aicli multi claude aider codex --task "Add WebSocket handler" --pipeline
```

### Task Smart
Auto-selectare bazată pe strategie:
- `best` — top 3 instalați capabili (claude, codex, opencode)
- `oss` — doar OSS
- `free` — cu free tier
- `local` — offline only
- `all` — toți instalați

```bash
aicli task -t "Audit security" --strategy all -o audit.json
```

## API Keys

Fiecare provider vendor-first necesită un API key. Setează-le în shell:

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export OPENAI_API_KEY="sk-..."
export GEMINI_API_KEY="AIzaSy..."
export GITHUB_TOKEN="ghp_..."
```

Sau direct prin CLI (valabil în sesiunea curentă):
```bash
aicli keys --set claude=sk-ant-...
```

## License

MIT — George Pricop / [github.com/Gzeu](https://github.com/Gzeu)
