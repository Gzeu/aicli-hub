"""Tests for runner module."""
import pytest
import time
from unittest.mock import patch, MagicMock
from aicli_hub.providers import PROVIDER_MAP
from aicli_hub.runner import run_parallel, run_pipeline


MOCK_RESULT = MagicMock()
MOCK_RESULT.returncode = 0
MOCK_RESULT.stdout = "Mock output from provider"
MOCK_RESULT.stderr = ""


def test_run_parallel_not_installed():
    providers = [PROVIDER_MAP["claude"], PROVIDER_MAP["aider"]]
    with patch("aicli_hub.runner.is_installed", return_value=False):
        results = run_parallel(providers, "test task")
    for pid in ["claude", "aider"]:
        assert results[pid]["status"] == "not_installed"


def test_run_parallel_success():
    providers = [PROVIDER_MAP["gemini"]]
    with patch("aicli_hub.runner.is_installed", return_value=True), \
         patch("subprocess.run", return_value=MOCK_RESULT):
        results = run_parallel(providers, "test task")
    assert results["gemini"]["status"] == "ok"
    assert "Mock output" in results["gemini"]["output"]


def test_run_pipeline_skips_not_installed():
    with patch("aicli_hub.runner.is_installed", return_value=False):
        results = run_pipeline(["claude", "aider"], "test task")
    assert results == {}


def test_run_pipeline_success():
    with patch("aicli_hub.runner.is_installed", return_value=True), \
         patch("subprocess.run", return_value=MOCK_RESULT):
        results = run_pipeline(["gemini"], "implement feature X")
    assert results["gemini"]["status"] == "ok"


def test_run_parallel_output_file(tmp_path):
    import json
    out = str(tmp_path / "results.json")
    providers = [PROVIDER_MAP["gemini"]]
    with patch("aicli_hub.runner.is_installed", return_value=True), \
         patch("subprocess.run", return_value=MOCK_RESULT):
        run_parallel(providers, "test", output_file=out)
    with open(out) as f:
        data = json.load(f)
    assert "task" in data
    assert "results" in data
    assert "gemini" in data["results"]
