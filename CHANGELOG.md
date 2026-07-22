# Changelog

All notable changes to aicli-hub will be documented here.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
Versioning: [SemVer](https://semver.org/)

---

## [Unreleased]

### Planned
- TUI interactive menu (curses/textual)
- Config file support (`~/.aicli/config.toml`)
- Saved profiles / presets
- Plugin system for custom providers
- Output diffing across parallel runs
- Cost estimator per run
- WebSocket streaming output support
- Docker wrapper mode

---

## [1.0.0] - 2026-07-22

### Added
- 16 providers: Claude Code, Codex CLI, Gemini CLI, GitHub Copilot CLI,
  Amazon Q Dev CLI, Qwen Code CLI, Grok Build CLI, OpenCode, Aider,
  Kilo Code CLI, Goose, Cline, OpenHands, Agent-CLI, ai-cli, AgentForge CLI
- `aicli list` — filterable provider table (type, oss, installed, tags)
- `aicli info <id>` — detailed provider card
- `aicli compare <id> <id> ...` — side-by-side comparison table
- `aicli search <query>` — search by name, tag, model, description
- `aicli status` — install + API key health dashboard
- `aicli install <id>` / `--all` / `--type <type>` / `--dry-run`
- `aicli uninstall <id>`
- `aicli run <id>` — single provider runner (interactive + batch)
- `aicli multi <id...> --task` — parallel multi-agent runner (threading)
- `aicli multi --pipeline` — sequential pipeline (context chaining)
- `aicli task --strategy` — smart task runner (best/oss/free/local/all)
- `aicli keys` — API key management
- `aicli profile` — save/load/list named provider profiles
- `aicli config` — persistent config management
- Rich TUI interactive menu (`aicli menu`)
- Provider registry with full metadata (models, pricing, tags, env keys)
- JSON output for all multi-agent runs
- Example scripts: trading workflow, OSS-only workflow
- Full test suite (pytest)
- CI/CD GitHub Actions workflow
