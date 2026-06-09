# WiFiGuard-CLI Makefile
# Cross-platform build automation

.PHONY: install test lint clean build dist run help

PYTHON := python3
PIP := pip3
PACKAGE := wifiguard-cli

help:
	@echo "🛡️ WiFiGuard-CLI Build Commands"
	@echo ""
	@echo "  make install    Install package in development mode"
	@echo "  make test       Run unit tests"
	@echo "  make lint       Run code linting"
	@echo "  make build      Build distribution packages"
	@echo "  make dist       Create source and wheel distributions"
	@echo "  make clean      Clean build artifacts"
	@echo "  make run        Run interactive TUI"
	@echo "  make scan       Run quick network scan"

install:
	$(PIP) install -e .

test:
	$(PYTHON) -m pytest tests/ -v --tb=short

lint:
	$(PYTHON) -m flake8 src/wifiguard/ --max-line-length=120
	$(PYTHON) -m pylint src/wifiguard/ --disable=C,R

build: clean
	$(PYTHON) -m build

dist: build
	$(PYTHON) -m twine check dist/*

clean:
	rm -rf build/ dist/ *.egg-info/ .pytest_cache/ .coverage htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

run:
	$(PYTHON) -m wifiguard

scan:
	$(PYTHON) -m wifiguard scan --quick
