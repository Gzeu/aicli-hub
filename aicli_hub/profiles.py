"""Named provider profiles / presets."""
import json
from typing import Dict, List, Optional
from .config import PROFILES_FILE, ensure_config_dir


def load_profiles() -> Dict[str, dict]:
    ensure_config_dir()
    if PROFILES_FILE.exists():
        with open(PROFILES_FILE) as f:
            return json.load(f)
    return _default_profiles()


def save_profiles(profiles: Dict[str, dict]):
    ensure_config_dir()
    with open(PROFILES_FILE, "w") as f:
        json.dump(profiles, f, indent=2)


def _default_profiles() -> Dict[str, dict]:
    return {
        "coding": {
            "description": "Best providers for coding tasks",
            "providers": ["claude", "codex", "aider"],
            "mode": "parallel",
            "strategy": "best",
        },
        "review": {
            "description": "Pipeline: plan + implement + review",
            "providers": ["claude", "aider", "codex"],
            "mode": "pipeline",
            "strategy": "best",
        },
        "oss": {
            "description": "All OSS providers only",
            "providers": ["opencode", "aider", "goose", "cline", "openhands"],
            "mode": "parallel",
            "strategy": "oss",
        },
        "free": {
            "description": "Providers with free tier",
            "providers": ["gemini", "opencode", "aider"],
            "mode": "parallel",
            "strategy": "free",
        },
        "local": {
            "description": "Local-first, no cloud",
            "providers": ["agent-cli"],
            "mode": "parallel",
            "strategy": "local",
        },
        "trading": {
            "description": "Optimal stack for quant/trading code tasks",
            "providers": ["claude", "aider", "opencode"],
            "mode": "pipeline",
            "strategy": "best",
        },
    }


def get_profile(name: str) -> Optional[dict]:
    return load_profiles().get(name)


def create_profile(name: str, providers: List[str], mode: str = "parallel",
                   description: str = "") -> dict:
    profiles = load_profiles()
    profiles[name] = {
        "description": description,
        "providers": providers,
        "mode": mode,
        "strategy": "custom",
    }
    save_profiles(profiles)
    return profiles[name]


def delete_profile(name: str) -> bool:
    profiles = load_profiles()
    if name in profiles:
        del profiles[name]
        save_profiles(profiles)
        return True
    return False


def list_profiles() -> Dict[str, dict]:
    return load_profiles()
