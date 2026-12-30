"""Persistent config management (~/.aicli/config.toml)."""
import os
import json
from pathlib import Path
from typing import Any, Dict, Optional

CONFIG_DIR = Path.home() / ".aicli"
CONFIG_FILE = CONFIG_DIR / "config.json"
PROFILES_FILE = CONFIG_DIR / "profiles.json"

_config_cache: Optional[Dict[str, Any]] = None


def ensure_config_dir():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> Dict[str, Any]:
    global _config_cache
    if _config_cache is not None:
        return _config_cache

    ensure_config_dir()
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE) as f:
            _config_cache = json.load(f)
    else:
        _config_cache = _default_config()
    return _config_cache


def save_config(cfg: Dict[str, Any]):
    global _config_cache
    ensure_config_dir()
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)
    _config_cache = cfg


def _default_config() -> Dict[str, Any]:
    return {
        "default_strategy": "best",
        "default_output_dir": str(Path.home() / ".aicli" / "outputs"),
        "timeout_seconds": 300,
        "parallel_max_workers": 8,
        "pipeline_context_max_chars": 4000,
        "log_runs": True,
        "theme": "dark",
    }


def get(key: str, default: Any = None) -> Any:
    return load_config().get(key, default)


def set_value(key: str, value: Any):
    cfg = load_config()
    cfg[key] = value
    save_config(cfg)


def reset():
    save_config(_default_config())


# --- API keys persistence (optional: write to config, not env) ---

def get_api_key(env_key: str) -> Optional[str]:
    """Get API key: env var first, then config file."""
    val = os.environ.get(env_key)
    if val:
        return val
    cfg = load_config()
    return cfg.get("api_keys", {}).get(env_key)


def save_api_key(env_key: str, value: str):
    """Persist API key to config file (not env)."""
    cfg = load_config()
    if "api_keys" not in cfg:
        cfg["api_keys"] = {}
    cfg["api_keys"][env_key] = value
    save_config(cfg)
    # Also inject into current process env
    os.environ[env_key] = value
