"""Tests for installer module."""
import pytest
from unittest.mock import patch, MagicMock
from aicli_hub.providers import PROVIDER_MAP
from aicli_hub.installer import is_installed, check_env_key


def test_is_installed_missing_binary():
    p = PROVIDER_MAP["claude"]
    with patch("shutil.which", return_value=None):
        assert is_installed(p) is False


def test_is_installed_found_binary():
    p = PROVIDER_MAP["aider"]
    with patch("shutil.which", return_value="/usr/local/bin/aider"):
        assert is_installed(p) is True


def test_check_env_key_not_set(monkeypatch):
    p = PROVIDER_MAP["claude"]
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    result = check_env_key(p)
    assert result is None


def test_check_env_key_set(monkeypatch):
    p = PROVIDER_MAP["claude"]
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test1234567890abcd")
    result = check_env_key(p)
    assert result is not None
    assert "****" in result


def test_check_env_key_no_key_required():
    p = PROVIDER_MAP["aider"]  # env_key is None
    result = check_env_key(p)
    assert result == "N/A (no key required)"


def test_install_dry_run(capsys):
    p = PROVIDER_MAP["gemini"]
    with patch("shutil.which", return_value=None):
        from aicli_hub.installer import install
        result = install(p, dry_run=True)
        assert result is True
