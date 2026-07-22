"""Tests for profiles module."""
import pytest
import json
from pathlib import Path
from unittest.mock import patch
from aicli_hub.profiles import (
    load_profiles, create_profile, delete_profile,
    get_profile, list_profiles, _default_profiles
)


def test_default_profiles_exist():
    defaults = _default_profiles()
    assert "coding" in defaults
    assert "trading" in defaults
    assert "oss" in defaults


def test_default_profile_trading():
    p = _default_profiles()["trading"]
    assert "claude" in p["providers"]
    assert p["mode"] == "pipeline"


def test_create_and_delete_profile(tmp_path):
    profiles_file = tmp_path / "profiles.json"
    with patch("aicli_hub.profiles.PROFILES_FILE", profiles_file), \
         patch("aicli_hub.profiles.ensure_config_dir"):
        profiles_file.write_text(json.dumps(_default_profiles()))
        created = create_profile("test_profile", ["aider", "gemini"], mode="parallel", description="test")
        assert created["providers"] == ["aider", "gemini"]
        ok = delete_profile("test_profile")
        assert ok is True
        ok2 = delete_profile("nonexistent")
        assert ok2 is False


def test_get_profile_default():
    with patch("aicli_hub.profiles.PROFILES_FILE", Path("/nonexistent/path.json")):
        profile = get_profile("coding")
        assert profile is not None
        assert "providers" in profile
