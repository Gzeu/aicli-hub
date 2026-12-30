"""Tests for utils module."""
from aicli_hub.utils import estimate_cost, format_duration


def test_estimate_cost_known_provider():
    result = estimate_cost("claude", 10000)
    assert "$" in result
    assert "10,000" in result


def test_estimate_cost_free_provider():
    result = estimate_cost("aider", 10000)
    assert "subscription" in result or "depends" in result


def test_estimate_cost_local():
    result = estimate_cost("agent-cli", 50000)
    assert "subscription" in result or "depends" in result


def test_format_duration_seconds():
    assert format_duration(5.5) == "5.5s"
    assert format_duration(59.9) == "59.9s"


def test_format_duration_minutes():
    assert format_duration(90) == "1m30s"
    assert format_duration(3600) == "60m00s"


def test_format_duration_invalid_input():
    try:
        format_duration(None)
    except (TypeError, ValueError):
        pass
    else:
        # If it doesn't raise, it should at least not crash silently with wrong type
        assert isinstance(format_duration(None), str)
