"""Tests for provider registry."""
import pytest
from aicli_hub.providers import PROVIDERS, PROVIDER_MAP, Provider


def test_providers_not_empty():
    assert len(PROVIDERS) >= 16


def test_provider_map_keys_match_ids():
    for pid, p in PROVIDER_MAP.items():
        assert pid == p.id


def test_all_providers_have_required_fields():
    for p in PROVIDERS:
        assert p.id
        assert p.name
        assert p.type in ("vendor-first", "multi-provider", "local-first", "framework")
        assert p.install_cmd
        assert p.run_cmd
        assert isinstance(p.oss, bool)
        assert isinstance(p.enterprise, bool)
        assert len(p.models) >= 1
        assert len(p.tags) >= 1


def test_provider_ids_are_unique():
    ids = [p.id for p in PROVIDERS]
    assert len(ids) == len(set(ids))


def test_install_types_valid():
    valid = {"npm", "pip", "curl", "binary"}
    for p in PROVIDERS:
        assert p.install_type in valid, f"{p.id} has invalid install_type: {p.install_type}"


def test_get_by_id():
    p = PROVIDER_MAP.get("claude")
    assert p is not None
    assert p.name == "Claude Code"
    assert p.env_key == "ANTHROPIC_API_KEY"


def test_oss_providers_have_license():
    for p in PROVIDERS:
        if p.oss:
            assert p.license, f"{p.id} is OSS but has no license string"


def test_filter_by_type():
    vendor = [p for p in PROVIDERS if p.type == "vendor-first"]
    multi = [p for p in PROVIDERS if p.type == "multi-provider"]
    assert len(vendor) >= 5
    assert len(multi) >= 5


def test_filter_oss():
    oss = [p for p in PROVIDERS if p.oss]
    assert len(oss) >= 7


def test_filter_by_tag():
    git_tagged = [p for p in PROVIDERS if "git" in p.tags]
    assert any(p.id == "aider" for p in git_tagged)
