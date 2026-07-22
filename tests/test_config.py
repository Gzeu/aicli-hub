"""Tests for config module."""
import json
import pytest
from pathlib import Path
from unittest.mock import patch
from aicli_hub.config import _default_config, get, set_value, save_api_key, get_api_key


def test_default_config_keys():
    cfg = _default_config()
    assert "default_strategy" in cfg
    assert "timeout_seconds" in cfg
    assert "log_runs" in cfg
    assert cfg["default_strategy"] == "best"


def test_get_api_key_from_env(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-123")
    val = get_api_key("ANTHROPIC_API_KEY")
    assert val == "sk-test-123"


def test_get_api_key_missing(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with patch("aicli_hub.config.CONFIG_FILE", Path("/nonexistent/config.json")):
        val = get_api_key("OPENAI_API_KEY")
        assert val is None


def test_save_and_load_config(tmp_path):
    cfg_file = tmp_path / "config.json"
    with patch("aicli_hub.config.CONFIG_FILE", cfg_file), \
         patch("aicli_hub.config.ensure_config_dir"):
        cfg_file.write_text(json.dumps(_default_config()))
        set_value("timeout_seconds", 600)
        reloaded = json.loads(cfg_file.read_text())
        assert reloaded["timeout_seconds"] == 600
