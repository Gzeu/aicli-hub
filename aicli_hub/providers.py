"""Provider registry for all supported AI CLI tools."""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Provider:
    name: str
    id: str
    type: str  # vendor-first | multi-provider | local-first | framework
    models: List[str]
    free_tier: str
    pricing: str
    enterprise: bool
    oss: bool
    license: str
    install_cmd: str
    install_type: str  # npm | pip | curl | binary
    run_cmd: str
    env_key: Optional[str] = None
    description: str = ""
    tags: List[str] = field(default_factory=list)


PROVIDERS: List[Provider] = [
    Provider(
        name="Claude Code",
        id="claude",
        type="vendor-first",
        models=["claude-opus-4", "claude-sonnet-4", "claude-haiku-3-5"],
        free_tier="Mic free tier / credit prin cont Anthropic",
        pricing="Pay-as-you-go la tokeni; excelent reasoning profund",
        enterprise=True,
        oss=False,
        license="Closed-source (ecosistem MCP/extensii)",
        install_cmd="curl -fsSL https://claude.ai/install.sh | bash",
        install_type="curl",
        run_cmd="claude",
        env_key="ANTHROPIC_API_KEY",
        description="Agent Anthropic vendor-first, puternic la refactor si reasoning complex",
        tags=["reasoning", "refactor", "mcp", "coding"]
    ),
    Provider(
        name="Codex CLI",
        id="codex",
        type="vendor-first",
        models=["gpt-4.1", "gpt-4o", "o3", "o4-mini"],
        free_tier="Trial limitat / credit initial conturi noi",
        pricing="Pay-as-you-go; lider Terminal-Bench v2.1 (~83.4%)",
        enterprise=True,
        oss=False,
        license="Closed-source",
        install_cmd="npm install -g @openai/codex",
        install_type="npm",
        run_cmd="codex",
        env_key="OPENAI_API_KEY",
        description="CLI oficial OpenAI, lider benchmarks coding terminal",
        tags=["openai", "coding", "terminal", "benchmark-leader"]
    ),
    Provider(
        name="Gemini CLI",
        id="gemini",
        type="vendor-first",
        models=["gemini-2.5-pro", "gemini-2.5-flash", "gemini-1.5-pro"],
        free_tier="~1000 req/zi pentru anumite modele",
        pricing="Pay-as-you-go; rapid, bun frontend/tooling",
        enterprise=True,
        oss=True,
        license="OSS (repo public)",
        install_cmd="npm install -g @google/gemini-cli",
        install_type="npm",
        run_cmd="gemini",
        env_key="GEMINI_API_KEY",
        description="CLI Google OSS, multimodal, cel mai generos free tier",
        tags=["google", "multimodal", "free-tier", "oss", "fast"]
    ),
    Provider(
        name="GitHub Copilot CLI",
        id="copilot",
        type="vendor-first",
        models=["gpt-4o", "claude-sonnet", "gemini"],
        free_tier="Trial Copilot; nu permanent free",
        pricing="Copilot Individual abonament lunar",
        enterprise=True,
        oss=False,
        license="Closed-source",
        install_cmd="npm install -g @github/copilot-cli",
        install_type="npm",
        run_cmd="gh copilot",
        env_key="GITHUB_TOKEN",
        description="Integrat cu GitHub: PR review, explain, suggest comenzi shell",
        tags=["github", "copilot", "ide", "pr-review"]
    ),
    Provider(
        name="Amazon Q Dev CLI",
        id="amazonq",
        type="vendor-first",
        models=["amazon-q", "codewhisperer"],
        free_tier="Free tier limitat pentru dev (unele regiuni)",
        pricing="Abonament per-dev sau inclus in planuri AWS",
        enterprise=True,
        oss=False,
        license="Closed-source",
        install_cmd="pip install amazon-q-developer-cli",
        install_type="pip",
        run_cmd="q",
        env_key="AWS_ACCESS_KEY_ID",
        description="Integrat in ecosistem AWS, IAM, CloudWatch, CloudFormation",
        tags=["aws", "cloud", "iam", "infra"]
    ),
    Provider(
        name="Qwen Code CLI",
        id="qwen",
        type="vendor-first",
        models=["qwen-coder-plus", "qwen2.5-coder-32b", "qwen3-coder"],
        free_tier="Free limitat (ecosistem Alibaba)",
        pricing="Pay-as-you-go foarte ieftin; bun cost-sensitive",
        enterprise=True,
        oss=False,
        license="Partial OSS (unele tool-uri)",
        install_cmd="npm install -g qwen-code",
        install_type="npm",
        run_cmd="qwen",
        env_key="DASHSCOPE_API_KEY",
        description="CLI Alibaba/Qwen, cost-eficient, bun pt volum mare",
        tags=["alibaba", "cheap", "coding", "china"]
    ),
    Provider(
        name="Grok Build CLI",
        id="grok",
        type="vendor-first",
        models=["grok-3", "grok-3-mini"],
        free_tier="Free limitat / promotional",
        pricing="Pay-as-you-go; coding & infra management",
        enterprise=False,
        oss=False,
        license="Closed-source",
        install_cmd="npm install -g grok-cli",
        install_type="npm",
        run_cmd="grok",
        env_key="XAI_API_KEY",
        description="CLI xAI Grok, orientat coding si infra, integrat X ecosystem",
        tags=["xai", "grok", "infra", "coding"]
    ),
    Provider(
        name="OpenCode",
        id="opencode",
        type="multi-provider",
        models=["openai/*", "anthropic/*", "gemini/*", "groq/*", "ollama/*"],
        free_tier="Tool gratuit; free tier = ce ofera fiecare provider",
        pricing="Platesti direct la provideri; OpenCode 0 markup",
        enterprise=False,
        oss=True,
        license="MIT",
        install_cmd="npm install -g opencode-ai",
        install_type="npm",
        run_cmd="opencode",
        env_key=None,
        description="Cel mai popular agent OSS (~165k stars), 75+ provideri",
        tags=["oss", "multi-provider", "popular", "no-markup"]
    ),
    Provider(
        name="Aider",
        id="aider",
        type="multi-provider",
        models=["gpt-4o", "claude-opus-4", "gemini-2.5-pro", "ollama/*"],
        free_tier="OSS; nu are free compute - tu platesti modelele",
        pricing="Cost = doar costul LLM; ideal Git-first coding",
        enterprise=False,
        oss=True,
        license="Apache-2.0",
        install_cmd="pipx install aider-chat",
        install_type="pip",
        run_cmd="aider",
        env_key=None,
        description="Git-centric coding agent, foarte activ OSS, editeaza fisiere direct",
        tags=["git", "oss", "file-edit", "multi-model"]
    ),
    Provider(
        name="Kilo Code CLI",
        id="kilo",
        type="multi-provider",
        models=["500+ modele via gateway: Claude, GPT, Gemini, DeepSeek, Qwen"],
        free_tier="Trial eventual; nu compute free, doar gateway",
        pricing="Pay-as-you-go fara markup semnificativ",
        enterprise=True,
        oss=True,
        license="CLI OSS, backend SaaS",
        install_cmd="npm install -g @kiloai/code-cli",
        install_type="npm",
        run_cmd="kilo",
        env_key="KILO_API_KEY",
        description="Gateway 500+ modele sub un singur key, team features",
        tags=["gateway", "multi-model", "unified", "team"]
    ),
    Provider(
        name="Goose",
        id="goose",
        type="multi-provider",
        models=["openai/*", "anthropic/*", "gemini/*", "ollama/*"],
        free_tier="Tool gratuit; compute la provider",
        pricing="Terminal-first minimalism; ideal CI/CD",
        enterprise=False,
        oss=True,
        license="Apache-2.0",
        install_cmd="npm install -g @block/goose-cli",
        install_type="npm",
        run_cmd="goose",
        env_key=None,
        description="Terminal-first agent OSS, bun pentru automatizare si pipeline",
        tags=["terminal", "oss", "cicd", "minimalist"]
    ),
    Provider(
        name="Cline",
        id="cline",
        type="multi-provider",
        models=["openai/*", "anthropic/*", "gemini/*", "ollama/*"],
        free_tier="Tool OSS gratuit; compute la provider",
        pricing="Flexibil; integrat terminal sau TUI",
        enterprise=False,
        oss=True,
        license="MIT",
        install_cmd="npm install -g cline",
        install_type="npm",
        run_cmd="cline",
        env_key=None,
        description="Multi-provider OSS orientat code editing si orchestration",
        tags=["oss", "tui", "orchestration", "code-editing"]
    ),
    Provider(
        name="OpenHands",
        id="openhands",
        type="multi-provider",
        models=["openai/*", "anthropic/*", "gemini/*", "ollama/*"],
        free_tier="Tool OSS gratuit; compute la provider",
        pricing="Self-hosted; agent complet cu browser + shell",
        enterprise=True,
        oss=True,
        license="MIT",
        install_cmd="pip install openhands-ai",
        install_type="pip",
        run_cmd="openhands",
        env_key=None,
        description="Agent OSS complet: browser, shell, file editing, orchestrare",
        tags=["oss", "browser", "shell", "full-agent"]
    ),
    Provider(
        name="Agent-CLI (basnijholt)",
        id="agent-cli",
        type="local-first",
        models=["ollama/*", "lmstudio/*"],
        free_tier="Tool + modele locale = practic free (cost hardware)",
        pricing="Privacy-first, offline, prototipare low-cost",
        enterprise=False,
        oss=True,
        license="MIT",
        install_cmd="pip install agent-cli",
        install_type="pip",
        run_cmd="agent",
        env_key=None,
        description="Local-first agent, fara cloud, ideal on-prem sau privacy-heavy",
        tags=["local", "offline", "privacy", "ollama"]
    ),
    Provider(
        name="ai-cli",
        id="ai-cli",
        type="multi-provider",
        models=["orice model via AI Gateway API"],
        free_tier="Fara compute propriu; free tier de la gateway",
        pricing="Pay-as-you-go la gateway; CLI gratuit",
        enterprise=True,
        oss=True,
        license="OSS (Node 20+)",
        install_cmd="npm install -g ai-cli",
        install_type="npm",
        run_cmd="ai",
        env_key="AI_GATEWAY_KEY",
        description="CLI mic OSS multi-provider via gateway",
        tags=["gateway", "oss", "lightweight"]
    ),
    Provider(
        name="AgentForge CLI",
        id="agentforge",
        type="framework",
        models=["openai/*", "anthropic/*", "gemini/*"],
        free_tier="Scaffolder gratuit; compute = provider",
        pricing="Framework TS pentru proiecte agentice rapide",
        enterprise=False,
        oss=True,
        license="OSS",
        install_cmd="npm install -g @agentforge/cli",
        install_type="npm",
        run_cmd="agentforge",
        env_key=None,
        description="Scaffolder proiecte agentice TypeScript, standard template team",
        tags=["framework", "typescript", "scaffolding", "oss"]
    ),
]

PROVIDER_MAP = {p.id: p for p in PROVIDERS}
