.PHONY: install dev test lint format clean build publish

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest tests/ -v --cov=aicli_hub --cov-report=term-missing

lint:
	ruff check aicli_hub/ tests/
	python -m mypy aicli_hub/

format:
	ruff format aicli_hub/ tests/

clean:
	rm -rf build/ dist/ *.egg-info __pycache__ .pytest_cache htmlcov

build:
	python -m build

publish:
	python -m twine upload dist/*

# Quick demo
demo:
	aicli list

status:
	aicli status
